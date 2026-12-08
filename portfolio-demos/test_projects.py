import tempfile
import unittest
from pathlib import Path

from projects import BANK, LEDGER, EmployeeStore, reconcile, refund, travel, visa


class PortfolioTests(unittest.TestCase):
    def test_refunds(self):
        for carrier, gross, fee, waiver, expected in [
            ("Sky Meridian", "600", "35", False, "445.00"),
            ("Sky Meridian", "600", "35", True, "565.00"),
            ("Blue Dune", "500", "25", False, "225.00"),
            ("Blue Dune", "100", "25", False, "0.00"),
            ("Cedar Air", "300.50", "5.25", False, "235.25"),
            ("Cedar Air", "300", "0", True, "300.00"),
        ]:
            with self.subTest(carrier=carrier, gross=gross, waiver=waiver):
                self.assertEqual(refund(carrier, gross, fee, waiver)["Refund"], f"AED {expected}")

    def test_travel_policies(self):
        for tenant, grade, distance, fare, cap, pending in [
            ("Atlas Demo", "associate", 501, 400, 400, False),
            ("Atlas Demo", "associate", 501, 401, 400, True),
            ("Atlas Demo", "associate", 500, 399, 400, True),
            ("Harbor Demo", "associate", 501, 399, 250, True),
            ("Harbor Demo", "manager", 701, 650, 650, False),
            ("Atlas Demo", "manager", 701, 700, 800, False),
        ]:
            with self.subTest(tenant=tenant, grade=grade, distance=distance, fare=fare):
                output = travel(tenant, grade, distance, fare)
                self.assertEqual(output["Fare cap"], f"AED {cap}")
                self.assertEqual(output["Status"], "Waiting for approval" if pending else "Within policy")

    def test_visa_fixtures(self):
        for query, months, ecr, split, check in [
            ("Dune City", 6, False, False, "No fixture flags"),
            ("ഡ്യൂൺ", 5, False, False, "passport below fixture minimum"),
            ("ड्यून", 8, True, False, "review ECR status"),
            ("Harbor City", 3, False, True, "review separate tickets"),
            ("ഹാർബർ", 3, False, False, "No fixture flags"),
            ("हार्बर", 2, False, False, "passport below fixture minimum"),
        ]:
            with self.subTest(query=query):
                self.assertEqual(visa(query, months, ecr, split)["Checks"], check)

    def test_reconciliation(self):
        self.assertEqual(reconcile(BANK, LEDGER), {
            "DEMO-101": "Matched · 125.50",
            "DEMO-102": "Mismatch · bank 80.00, ledger 75.00",
            "DEMO-103": "Bank only",
            "DEMO-104": "Ledger only",
        })
        with self.assertRaises(ValueError):
            reconcile(BANK + "\nDEMO-101,5", LEDGER)

    def test_employee_persistence(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "employees.sqlite"
            store = EmployeeStore(db)
            store.add("Avery Demo", "Operations")
            self.assertEqual(store.list(), [(1, "Avery Demo", "Operations", "Active")])
            store.deactivate(1)
            self.assertEqual(EmployeeStore(db).list(), [(1, "Avery Demo", "Operations", "Inactive")])


if __name__ == "__main__":
    unittest.main()
