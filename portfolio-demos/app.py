"""Local browser demos. Run with python app.py."""
import argparse
from decimal import InvalidOperation
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit

from projects import BANK, LEDGER, POLICIES, FARES, EmployeeStore, reconcile, refund, travel, visa

PAGES = {
    "bank": ("Bank reconciliation", "Compare a fictional bank statement with an internal ledger."),
    "refund": ("Fare & refund", "Retrieve a fictional fare rule and calculate the refund."),
    "travel": ("Travel approval", "Apply a tenant policy and review out-of-policy requests."),
    "visa": ("Visa rule lookup", "Search fictional rules in English, Malayalam or Hindi."),
    "hrms": ("Employee records", "Create and update fictional employee records.")
}


def field(label, name, value="", kind="text"):
    return f'<label>{label}<input name="{name}" type="{kind}" value="{escape(value)}" required></label>'


def select(label, name, options):
    return f'<label>{label}<select name="{name}">' + "".join(
        f'<option>{escape(option)}</option>' for option in options
    ) + "</select></label>"


def area(label, name, value):
    return f'<label>{label}<textarea name="{name}" rows="5" required>{escape(value)}</textarea></label>'


def form(body, label):
    return f'<form method="post">{body}<button>{label}</button></form>'


def results(values):
    entries = "".join(f'<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>' for k, v in values.items())
    return f'<h2>Run output</h2><dl>{entries}</dl>'


def render(project, data, server):
    output = ""
    error = ""
    action = data.get("action", "")
    try:
        if action == "bank":
            output = results(reconcile(data["bank"], data["ledger"]))
        elif action == "refund":
            output = results(refund(data["carrier"], data["gross"], data["fee"], data["waiver"] == "Yes"))
        elif action == "travel":
            decision = travel(data["tenant"], data["grade"], int(data["distance"]), int(data["fare"]))
            server.pending = decision if decision["Status"] == "Waiting for approval" else None
            output = results(decision)
            if server.pending:
                output += form('<input type="hidden" name="action" value="approve">', "Approve as demo manager")
        elif action == "approve":
            if server.pending is None:
                raise ValueError("Submit a request that requires approval first")
            output = results({**server.pending, "Status": "Approved by demo manager"})
            server.pending = None
        elif action == "visa":
            output = results(visa(data["query"], int(data["validity"]), data["ecr"] == "Yes", data["split"] == "Yes"))
        elif action == "add":
            server.employees.add(data["name"], data["department"])
        elif action == "deactivate":
            server.employees.deactivate(int(data["employee_id"]))
    except (ValueError, KeyError, InvalidOperation) as exc:
        error = f'<p role="alert">{escape(str(exc))}</p>'

    if project == "bank":
        controls = area("Bank statement CSV", "bank", data.get("bank", BANK)) + area(
            "Internal ledger CSV", "ledger", data.get("ledger", LEDGER))
        label = "Reconcile"
    elif project == "refund":
        controls = select("Carrier", "carrier", FARES) + field("Gross fare (AED)", "gross", "600")
        controls += field("Agency fee (AED)", "fee", "35") + select("Waiver", "waiver", ["No", "Yes"])
        label = "Calculate refund"
    elif project == "travel":
        controls = select("Tenant", "tenant", POLICIES) + select("Grade", "grade", ["associate", "manager"])
        controls += field("Distance (km)", "distance", "750", "number") + field("Fare (AED)", "fare", "520", "number")
        label = "Check policy"
    elif project == "visa":
        controls = field("Destination query", "query", "ഡ്യൂൺ") + field("Passport validity (months)", "validity", "4", "number")
        controls += select("ECR", "ecr", ["No", "Yes"]) + select("Separate tickets", "split", ["No", "Yes"])
        label = "Check sample rules"
    else:
        controls = field("Demo employee name", "name", "Avery Demo") + field("Department", "department", "Operations")
        label = "Add employee"
        rows = []
        for employee_id, name, department, status in server.employees.list():
            button = form(
                f'<input type="hidden" name="employee_id" value="{employee_id}">'
                '<input type="hidden" name="action" value="deactivate">', "Deactivate"
            ) if status == "Active" else ""
            rows.append(f'<tr><td>{escape(name)}</td><td>{escape(department)}</td><td>{status}</td><td>{button}</td></tr>')
        output = ('<h2>Employee directory</h2><table><thead><tr><th>Name</th><th>Department</th>'
                  '<th>Status</th><th>Action</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")
        project_action = "add"

    action_input = f'<input type="hidden" name="action" value="{project_action if project == "hrms" else project}">'
    return form(action_input + f'<div class="fields">{controls}</div>', label) + error + output


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.respond({})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length > 65536:
            self.send_error(413)
            return
        data = {key: value[-1] for key, value in parse_qs(
            self.rfile.read(length).decode(), keep_blank_values=True
        ).items()}
        self.respond(data)

    def respond(self, data):
        project = urlsplit(self.path).path.strip("/") or "bank"
        if project not in PAGES:
            self.send_error(404)
            return
        title, description = PAGES[project]
        nav = "".join(f'<a href="/{key}" {"aria-current=page" if key == project else ""}>{name}</a>'
                      for key, (name, _) in PAGES.items())
        body = render(project, data, self.server)
        response = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Automation Portfolio</title>
<style>
* {{box-sizing:border-box}} body {{margin:0;background:#f4f5f1;color:#162923;font:16px system-ui,sans-serif}}
header {{background:#173d31;color:#fff;padding:22px max(24px,calc((100vw - 1000px)/2))}}
header strong {{font-size:19px}} nav {{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}}
nav a {{color:#e4f4ea;text-decoration:none;padding:7px 10px;border-radius:5px}}
nav a[aria-current] {{background:#d8f3df;color:#173d31}}
main {{max-width:1000px;margin:auto;padding:22px 24px 40px}}
h1 {{margin:0;font-size:clamp(32px,5vw,48px);letter-spacing:-.04em}}
p {{color:#41554c;margin:6px 0 18px}} .notice {{font-size:13px;color:#41554c;margin-bottom:10px}}
.fields {{display:grid;grid-template-columns:repeat(auto-fit,minmax(235px,1fr));gap:12px}}
label {{display:grid;gap:5px;font-weight:600}} input,select,textarea {{width:100%;padding:8px;
border:1px solid #a2b4a9;border-radius:5px;background:white;font:inherit;color:inherit}}
textarea {{font:14px monospace}} button {{margin-top:10px;background:#1c5c45;color:white;border:0;
border-radius:5px;padding:9px 14px;font:600 15px system-ui;cursor:pointer}}
h2 {{margin:14px 0 7px;font-size:19px}} dl {{margin:0;display:grid;gap:4px}}
dl div {{background:white;border-left:4px solid #5d9b77;padding:6px 10px;
display:grid;grid-template-columns:minmax(125px,1fr) 2fr;gap:8px}}
dt {{color:#41554c}} dd {{margin:0;font-weight:650}} table {{width:100%;border-collapse:collapse;background:white}}
td,th {{text-align:left;padding:8px;border-bottom:1px solid #d6e0d8}} td button {{margin:0}}
[role=alert] {{color:#9a2929}}
</style><header><strong>Automation Portfolio</strong><nav aria-label="Projects">{nav}</nav></header>
<main><div class="notice">Portfolio recreation · Synthetic data</div><h1>{title}</h1><p>{description}</p>{body}</main></html>""".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--port", type=int, default=8000)
    cli.add_argument("--db", default="employees.sqlite")
    args = cli.parse_args()
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.pending = None
        server.employees = EmployeeStore(args.db)
        print(f"Serving http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()
