# AI automation interview portfolio

Five runnable portfolio recreations using synthetic data. These demonstrations were created with AI assistance for interview practice. They contain no employer code, records, or credentials and do not verify prior deployment, business impact, or test results.

| Project | What to demonstrate | Evidence |
| --- | --- | --- |
| Bank reconciliation | Read two CSV inputs and show exact matches, exceptions, and missing records | [Screenshot](evidence/bank.png) · [MP4](evidence/bank.mp4?raw=true) |
| Fare and refund | Retrieve a fictional carrier rule and calculate an AED 445 refund from a 600 fare, 120 penalty, and 35 fee | [Screenshot](evidence/refund.png) · [MP4](evidence/refund.mp4?raw=true) |
| Travel approval | Apply a tenant policy, pause an over-cap request, and approve it with the demo manager action | [Pending](evidence/travel-pending.png) · [Approved](evidence/travel.png) · [MP4](evidence/travel.mp4?raw=true) |
| Multilingual visa rules | Look up a fictional destination using English, Malayalam, or Hindi and check its fixture rules | [Screenshot](evidence/visa.png) · [MP4](evidence/visa.mp4?raw=true) |
| Employee records | Add a fictional employee to SQLite, then deactivate the record | [Screenshot](evidence/hrms.png) · [MP4](evidence/hrms.mp4?raw=true) |

Each silent clip records a browser session running the application. If GitHub presents a download prompt, open the downloaded MP4 in a local player.

## Run locally

Use Python 3.10 or newer. No third-party Python packages, API keys, or account connections are required.

```sh
cd portfolio-demos
python app.py
```

Open http://127.0.0.1:8000 and select a project. Run the checks in a separate terminal:

```sh
cd portfolio-demos
python -m unittest -v
```

## Implementation and demo scope

- **Bank reconciliation** compares unique references and decimal amounts in CSV inputs. This demo starts at structured CSV and has no PDF OCR or n8n integration.
- **Fare and refund** fuses BM25 and term-frequency cosine rankings using reciprocal rank fusion. It uses small synthetic rules and decimal arithmetic. It does not include live GDS data, learned embeddings, or an ATPCO parser.
- **Travel approval** uses an in-memory pending request in a single-user, loopback-only app. It demonstrates tenant-specific policy lookup and approval state without production authentication, durable checkpoints, or LangGraph.
- **Visa rules** use keyword matching over two fictional destinations and fixture rules. The results are for software demonstration only and cannot be used as travel guidance.
- **Employee records** are written to a local SQLite file. Use `python app.py --db demo-session.sqlite` to start with an empty database if the named file does not yet exist.

The suite includes six synthetic scenarios each for fare, travel policy, and multilingual lookup, plus reconciliation and employee persistence checks. The browser recordings show the application paths, including travel approval from pending to approved.
