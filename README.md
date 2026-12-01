# AI Email Triage Automation with n8n

A hybrid workflow that converts incoming support emails into structured records containing sender, company, request type and urgency. JavaScript handles identity mapping and safety checks; an OpenAI model handles natural-language classification.

## Test results

The manual benchmark (n8n execution 33) processed 20 synthetic emails with 20 valid model outputs.

| Metric | Result |
|---|---:|
| Sender | 20/20 |
| Company | 20/20 |
| Request type | 19/20 |
| Urgency | 20/20 |
| Overall field accuracy | 79/80 (98.75%) |
| Complete record accuracy | 19/20 (95%) |
| Complete records with proposed business labels | 20/20 (100%) |

The only mismatch against the original labels was a payment question classified as Billing instead of Ambiguous. Billing is the proposed revised business label. Both label sets are retained in the evaluation. The samples informed the prompt design; these figures are not independent production accuracy estimates.

Safety decisions: 16 Candidate, 3 Review, 1 Duplicate.

## Repository files

| File | Description |
|---|---|
| [email-triage-workflow.json](email-triage-workflow.json) | Importable n8n workflow |
| [setup-guide.md](setup-guide.md) | Setup, configuration and retesting instructions |
| [ai-prompt-and-schema.md](ai-prompt-and-schema.md) | Model instructions and structured output schema |
| [test-results.csv](test-results.csv) | Actual per-email extraction results from execution 33 |
| [accuracy-report.md](accuracy-report.md) | Accuracy, safety outcomes and limitations |
| [logic-test-results.txt](logic-test-results.txt) | Isolated JavaScript checks using mocked AI responses |

## Workflow design

- **Input:** manual trigger with 20 embedded synthetic emails, or Gmail trigger scoped to unread inbox mail with the triage-demo label.
- **Normalize Email:** extracts sender, uses a fictional domain-to-company registry, generates a SHA-256 fingerprint, and identifies suspicious or incomplete messages and in-batch duplicates.
- **Safe To Classify?:** live emails with safety flags bypass the model and receive a review or duplicate decision. Synthetic samples all reach the model for comparable extraction scoring.
- **Information Extractor:** OpenAI model classifies request type and urgency only, without action tools.
- **Validate Model Result:** checks allowed values and routes ambiguous or invalid output for review.
- **Test mode:** evaluates all 20 samples against both reference label sets and appends all 20 extracted records to the separate Records table. It does not write to the live-only table.
- **Live mode:** appends finalized results (including rejected or batch-duplicate emails) to Records. A separate branch checks existing message IDs or fingerprints before writing eligible candidate/review records to Email Triage V2.

The **Records** Data Table has four string columns: sender, company, request_type, urgency. Test and live records share this table; it has no source, execution ID or safety-decision column, so runs cannot be distinguished from these four fields alone. Each test run appends another 20 rows. Skipped AI classifications have blank request type and urgency. Never use Records as a deduplicated ticket queue. The live-only Email Triage V2 table retains nine columns: message_id, sender, company, subject, fingerprint, request_type, urgency, decision, reason.

## Quick start

Download the [workflow JSON](email-triage-workflow.json) and import it into a new n8n workflow. Select your OpenAI/Gateway credential and follow the [setup guide](setup-guide.md). Keep the workflow unpublished until validation is complete.

The repository JSON is based on the latest user-exported workflow. For public sharing, credential bindings, instance/workflow identifiers and the configured Records table ID were removed, and the export was set inactive. Select the actual Records and live-only tables and connect Gmail and Gateway credentials after import. The new storage path was added after execution 33; its table writes require a fresh n8n run.

## Limitations and safety

- Gmail polling, the live safety-rejection branch and persistent Data Table insertion were not exercised during execution 33. The latest Records insertion has structural verification only, not a documented live execution. The exported live-only table IDs are placeholders; verify the duplicate lookup uses ANY (OR) matching after selecting the table.
- Duplicate lookup and insertion are not atomic. Production ticket creation needs transactional idempotency and unique constraints.
- Company mapping is provisional and does not authenticate sender identity. A verified CRM contact and trusted provider authentication are required in production.
- One model run per sample; test on unseen emails and repeat runs to assess variability.
- Candidate is a proposed record, never authorization to create a ticket. The workflow does not create real tickets.

See the [accuracy report](accuracy-report.md) for failure analysis and the [setup guide](setup-guide.md) for further testing.

## AI assistance

ChatGPT assisted with the improved workflow JSON, JavaScript validation, prompt engineering, documentation and isolated logic tests. The actual model benchmark was executed in n8n and its recorded results are included separately. Review and understand the implementation before deployment.
