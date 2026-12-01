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
- **Test mode:** evaluates all 20 samples against both reference label sets and appends every result to the separate Email Triage Results table. It does not write to the live-only table.
- **Live mode:** appends every finalized result (including rejected or batch-duplicate emails) to Email Triage Results, then separately checks existing message IDs or fingerprints before writing eligible candidate/review records to Email Triage V2.

The live-only Data Table uses nine string columns: message_id, sender, company, subject, fingerprint, request_type, urgency, decision, reason. The new **Email Triage Results** audit table uses those nine plus source (Test/Live), execution_id and sample. Each benchmark run appends 20 rows; filter by execution_id to see one run. Audit decisions are recorded before persistent duplicate filtering; an audit Candidate is not ticket authorization. Never use the audit table as the deduplicated ticket source.

## Quick start

Download the [workflow JSON](email-triage-workflow.json) and import it into a new n8n workflow. Select your OpenAI/Gateway credential and follow the [setup guide](setup-guide.md). Keep the workflow unpublished until validation is complete.

The repository JSON is the import template. Select the real Data Tables and connect Gmail and Gateway credentials. The unsupported builtInTools setting was removed. Credentials are not embedded in this repository. The new Save All Results node was added after execution 33; its table writes require a fresh n8n run.

## Limitations and safety

- Gmail polling, the live safety-rejection branch and persistent Data Table insertion were not exercised during execution 33. The new audit insertion has structural checks only, not a live execution.
- Duplicate lookup and insertion are not atomic. Production ticket creation needs transactional idempotency and unique constraints.
- Company mapping is provisional and does not authenticate sender identity. A verified CRM contact and trusted provider authentication are required in production.
- One model run per sample; test on unseen emails and repeat runs to assess variability.
- Candidate is a proposed record, never authorization to create a ticket. The workflow does not create real tickets.

See the [accuracy report](accuracy-report.md) for failure analysis and the [setup guide](setup-guide.md) for further testing.

## AI assistance

ChatGPT assisted with the improved workflow JSON, JavaScript validation, prompt engineering, documentation and isolated logic tests. The actual model benchmark was executed in n8n and its recorded results are included separately. Review and understand the implementation before deployment.
