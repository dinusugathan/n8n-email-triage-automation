# n8n Email Triage Automation

n8n workflows that read support emails and extract sender, company, request type and urgency into an n8n Data Table.

There are two versions. V2 is the current one.

| | V1 | V2 |
|---|---|---|
| n8n workflow | Email Request Extraction to Table (`MZdZLTmsZLbPlxR8`) | Email Triage V2 - Hybrid AI and Safety (`xzOXnoleexsAZiV8`) |
| Source | `workflow.workflow.ts` (n8n SDK) | `workflow.v2.json` (n8n JSON, imported into n8n) |
| Data table | Email Requests | Email Triage V2 |
| Company | guessed by the model | mapped from the sender domain in code (unknown domain -> `Unknown`) |
| Safety | prompt rule only | code checks before the AI call, schema validation after |
| Duplicates | none | in-batch duplicate flag, plus lookup by message ID and content hash before insert |
| Trigger | Gmail (every minute, unread) | Gmail (every minute, unread, `label:triage-demo in:inbox`) plus a manual trigger that runs 20 samples |
| Status | unpublished | unpublished |

## V2 nodes
1. **Run 20 Sample Emails** (Manual Trigger) -> **Load Original Fixtures** (Code): 20 embedded sample emails, each with expected labels.
2. **New Email** (Gmail Trigger v1.4): polls every minute for unread mail with the label `triage-demo` in the inbox; `simple: false` returns the full body.
3. **Normalize Email** (Code): lowercases and validates the sender, maps the domain to a company (`atlas.example` -> Atlas Trading, `cedar.example` -> Cedar Logistics, `orbit.example` -> Orbit Services, `palm.example` -> Palm Retail, else `Unknown`), builds a SHA-256 fingerprint of sender + subject + body, flags batch duplicates, and collects review reasons: invalid sender, unknown client, missing message ID, missing body, oversize text, suspicious instruction.
4. **Safe To Classify?** (IF): sends the email to the model only when `run_model` is true. Sample emails always go to the model.
5. **Extract Request Details** (Information Extractor v1.2) with **OpenAI Chat Model** (v1.3, `gpt-6-luna`, Gateway credits): classifies `request_type` and `urgency` only. See `PROMPT.v2.md`.
6. **Validate Model Result** (Code): checks the output against the allowed values, then sets `decision` to Candidate, Review or Duplicate, with a reason. An Ambiguous request type goes to Review.
7. **Record Safety Rejection** (Code): builds the same record for emails the safety gate blocked (no model call), as Review.
8. **Synthetic Test?** (IF): sample emails go to **Evaluate All 20** (Code), which scores the results against the expected labels and writes nothing. Live emails continue.
9. **Filter Duplicate Or Missing Key** (Code) -> **Skip Existing Rows** (Data Table, row does not exist; matches on message ID or fingerprint) -> **Save Triage Row** (Data Table insert).

Data table `Email Triage V2` (all strings): `message_id`, `sender`, `company`, `subject`, `fingerprint`, `request_type`, `urgency`, `decision`, `reason`.

Candidate means a proposed record, not authorization for any action. Review rows are quarantined by the `decision` column.

## Differences between `workflow.v2.json` and what is saved in n8n
- The data table ID is the real `Email Triage V2` table, not a placeholder.
- The Gmail trigger uses the connected Gmail account, and the model uses Gateway credits.
- The model node's `builtInTools` setting was removed because n8n rejected it.
- Node notes are not carried over, and nodes are grouped on the canvas.

## Results — V2 only
- [V2 accuracy report](ACCURACY.v2.md) and [V2 extraction results](results.v2.csv): live model run of 20 synthetic samples (execution 33).
- 79/80 fields correct (98.75%) and 19/20 complete records (95%) against the original reference labels; 20/20 complete records against the proposed business labels.
- [V2 isolated logic checks](V2_LOGIC_TESTS.txt): mocked-model checks, separate from the actual model benchmark.
- `PROMPT.md` and `workflow.workflow.ts` remain as historical V1 source only.

## Known limitations (V2)
- The Gmail trigger, the safety-reject branch and the real table insert have not been run live. The only verification of those paths used simulated output.
- The duplicate lookup and the insert are not atomic, so two runs at the same moment could still insert twice.
- Sample runs stop at scoring and do not write to the table.
