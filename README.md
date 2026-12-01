# AI Email Triage Automation (n8n)

A sample-only technical assessment using n8n, JavaScript, OpenAI structured extraction and Google Sheets.

## Submission evidence

- [Workflow JSON](email-triage-workflow.json)
- [Setup guide](setup-guide.md)
- [Accuracy and failure report](accuracy-report.md)
- [Historical 20-email test results](test-results.csv)
- [AI prompt and schema](ai-prompt-and-schema.md)

## Workflow

20 fictional emails → Normalize Email → Safety Gate → (safe) Extract Request Details → Validate Model Result → Evaluate Classified Emails and duplicate-filter/storage branch. Suspicious emails go directly to Blocked - Manual Review without reaching the model. The storage branch compares both message ID and SHA-256 fingerprint with prior Records rows before appending. Decision is retained; Review rows are not approved tickets.

## Evidence and limits

The initial real-model benchmark (execution 33, before the gate) scored 79/80 fields (98.75%) and 19/20 complete records (95%). On 1 December 2026 the submission Google Sheet was inspected: 18 distinct classified rows, one blocked row (sample 13, suspicious instruction), and no stored sample 11 (batch duplicate). The updated repository export reconstructs the documented live workflow from the prior export; it is not a fresh export from the user's n8n instance and has not been executed end-to-end. See setup guide for retesting.

No live mailbox or ticket creation is connected. Domain mapping is not authentication; review and verified CRM identity are mandatory before ticket creation. The regex gate cannot detect all malicious instructions. Duplicate checks do not guarantee concurrency safety. ChatGPT assisted with code, prompt, documentation, and checks; the initial benchmark was run in n8n.
