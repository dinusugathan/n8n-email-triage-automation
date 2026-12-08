"""Runnable portfolio recreations with fictional fixtures."""
import csv
import io
import math
import re
import sqlite3
from collections import Counter, defaultdict
from decimal import Decimal


def tokens(value):
    return re.findall(r"[\w]+", value.casefold())


FARES = {
    "Sky Meridian": ("economy domestic cancellation", 120),
    "Blue Dune": ("economy international cancellation", 250),
    "Cedar Air": ("flex domestic cancellation", 60),
}


def refund(carrier, gross, fee, waiver):
    candidates = {name: tokens(f"{name} {rule}") for name, (rule, _) in FARES.items()}
    query = tokens(f"{carrier} cancellation")
    lengths = [len(words) for words in candidates.values()]
    average_length = sum(lengths) / len(lengths)
    scores = {}
    similarities = {}
    query_vector = Counter(query)
    for name, words in candidates.items():
        vector = Counter(words)
        score = 0
        for term in query_vector:
            frequency = vector[term]
            document_frequency = sum(term in doc for doc in candidates.values())
            weight = math.log1p((len(candidates) - document_frequency + 0.5) /
                                (document_frequency + 0.5))
            score += weight * 2.2 * frequency / (
                frequency + 1.2 * (0.25 + 0.75 * len(words) / average_length)
            )
        scores[name] = score
        similarities[name] = sum(query_vector[t] * vector[t] for t in query_vector) / (
            math.sqrt(sum(n * n for n in query_vector.values())) *
            math.sqrt(sum(n * n for n in vector.values()))
        )
    fused = defaultdict(float)
    for ranking in (scores, similarities):
        for rank, name in enumerate(sorted(ranking, key=ranking.get, reverse=True), 1):
            fused[name] += 1 / (60 + rank)
    rule = max(fused, key=fused.get)
    if rule != carrier:
        raise ValueError("No matching carrier rule")
    gross = Decimal(gross)
    fee = Decimal(fee)
    if not gross.is_finite() or not fee.is_finite() or min(gross, fee) < 0:
        raise ValueError("Enter finite, nonnegative amounts")
    description, penalty = FARES[rule]
    applied = 0 if waiver else penalty
    return {"Retrieved rule": f"{rule} · {description} · AED {penalty}",
            "Airline penalty applied": f"AED {applied}",
            "Agency fee": f"AED {fee:.2f}",
            "Refund": f"AED {max(0, gross - applied - fee):.2f}"}


POLICIES = {"Atlas Demo": {"associate": 400, "manager": 800},
            "Harbor Demo": {"associate": 250, "manager": 650}}


def travel(tenant, grade, km, fare):
    cap = POLICIES[tenant][grade]
    if min(km, fare) < 0:
        raise ValueError("Distance and fare must be nonnegative")
    reason = []
    if fare > cap:
        reason.append("fare exceeds cap")
    if km <= 500:
        reason.append("route qualifies for surface travel review")
    return {"Policy": tenant, "Fare cap": f"AED {cap}",
            "Review reason": ", ".join(reason) or "within policy",
            "Status": "Waiting for approval" if reason else "Within policy"}


ROUTES = {
    "Dune City": ("dune", "ഡ്യൂൺ", "ड्यून"),
    "Harbor City": ("harbor", "ഹാർബർ", "हार्बर"),
}


def visa(query, validity, ecr, split):
    matches = [city for city, aliases in ROUTES.items()
               if any(alias in query.casefold() for alias in aliases)]
    if len(matches) != 1:
        raise ValueError("Enter a query naming exactly one demo destination")
    if validity < 0:
        raise ValueError("Passport validity must be nonnegative")
    city = matches[0]
    minimum = 6 if city == "Dune City" else 3
    flags = []
    if validity < minimum:
        flags.append("passport below fixture minimum")
    if ecr:
        flags.append("review ECR status")
    if split:
        flags.append("review separate tickets")
    return {"Retrieved fixture": f"{city} · {minimum}-month passport minimum",
            "Checks": ", ".join(flags) or "No fixture flags",
            "Status": "Review" if flags else "Pass"}


BANK = "reference,amount\nDEMO-101,125.50\nDEMO-102,80.00\nDEMO-103,24.00"
LEDGER = "reference,amount\nDEMO-101,125.50\nDEMO-102,75.00\nDEMO-104,40.00"


def parse_statement(source):
    parsed = {}
    reader = csv.DictReader(io.StringIO(source))
    if reader.fieldnames != ["reference", "amount"]:
        raise ValueError("Expected CSV columns reference,amount")
    for row in reader:
        reference = (row["reference"] or "").strip()
        if not reference or reference in parsed or not row["amount"] or None in row:
            raise ValueError("Each row requires a unique reference and amount")
        amount = Decimal(row["amount"])
        if not amount.is_finite():
            raise ValueError("Amounts must be finite")
        parsed[reference] = amount
    return parsed


def reconcile(bank, ledger):
    bank = parse_statement(bank)
    ledger = parse_statement(ledger)
    results = {}
    for reference in sorted(bank.keys() | ledger.keys()):
        if reference not in bank:
            results[reference] = "Ledger only"
        elif reference not in ledger:
            results[reference] = "Bank only"
        elif bank[reference] != ledger[reference]:
            results[reference] = f"Mismatch · bank {bank[reference]:.2f}, ledger {ledger[reference]:.2f}"
        else:
            results[reference] = f"Matched · {bank[reference]:.2f}"
    return results


class EmployeeStore:
    def __init__(self, path):
        self.path = path
        with sqlite3.connect(path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, department TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Active', 'Inactive')))""")

    def add(self, name, department):
        if not name.strip() or not department.strip():
            raise ValueError("Name and department are required")
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO employees(name, department, status) VALUES (?, ?, 'Active')",
                       (name.strip(), department.strip()))

    def deactivate(self, employee_id):
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE employees SET status = 'Inactive' WHERE id = ?", (employee_id,))

    def list(self):
        with sqlite3.connect(self.path) as db:
            return db.execute("SELECT id, name, department, status FROM employees ORDER BY id").fetchall()
