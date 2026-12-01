# AI Email Triage Automation with n8n

A sample-only hybrid assessment workflow that converts 20 embedded fictional support emails into structured records containing sender, company, request type and urgency. JavaScript handles identity mapping and safety checks; an OpenAI model handles natural-language classification.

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

The current workflow is a manual, sample-only demo with 11 nodes. No mailbox is required; two separate demo Data Tables are used.

1. **Run 20 Sample Emails:** starts the manual execution.
2. **Load Original Fixtures:** supplies the 20 embedded emails and reference labels.
3. **Normalize Email:** extracts sender, maps a fictional company registry, computes a SHA-256 fingerprint, and flags duplicates and suspicious or incomplete content.
4. **Extract Request Details / OpenAI Chat Model:** classify request type and urgency from subject and body only, with no action tools. All samples, including flagged examples, reach the classifier for comparable scoring.
5. **Validate Model Result:** checks output values and assigns Candidate, Review or Duplicate.
6. **Evaluate All 20:** scores both reference label sets.
7. **Save All Results:** separately appends each finalized sample to the Records table.
8. **Filter Duplicate Or Missing Key:** drops batch duplicates and rows without an ID or fingerprint from the deduplicated branch.
9. **Skip Existing Rows:** checks the Deduplicated Records table for an existing message ID OR fingerprint.
10. **Save Triage Row:** inserts eligible Candidate and Review records into Deduplicated Records, preserving decision and reason.

The **Records** Data Table has four string columns: sender, company, request_type, urgency. Every successful run appends 20 rows, including the deliberately duplicated email and review examples. Decisions and reasons are visible in execution output, not in the four-column table. The separate **Deduplicated Records** table has nine string columns: message_id, sender, company, subject, fingerprint, request_type, urgency, decision, reason. With an empty table and successful run, expect 19 unique rows (sample 11 repeats sample 01); a sequential repeat of the same samples should add zero unique rows. Review records are stored for review only. No tickets are created.

## Quick start

Download the [workflow JSON](email-triage-workflow.json) and import it into a new n8n workflow. Select your OpenAI/Gateway credential and follow the [setup guide](setup-guide.md). Keep the workflow unpublished until validation is complete.

The current JSON is derived from the user-exported workflow, with the Gmail trigger removed and the duplicate-prevention branch restored for samples. The model and both tables must be configured after importing; credentials and private instance identifiers are not included.

## Limitations and safety

- Execution 33 measured extraction on the same 20 synthetic samples. The simplified workflow preserves the benchmark code and prompt but has not been rerun in n8n. Table insertion still requires verification.
- The demo intentionally stores all 20 samples, including the batch duplicate. The separate branch is designed to prevent duplicates across runs; lookup and insertion are not atomic and require runtime validation. There is no live mailbox processing.
- Suspicious examples are flagged but deliberately classified for the benchmark. This is not proof of a live safety gate. The classifier has no action tools.
- Company mapping is provisional, not sender authentication. A production deployment would need verified CRM identities, safety gating, persistent atomic deduplication and human review.
- One model run per sample; assess unseen emails and repeat runs before claiming production accuracy.

See the [accuracy report](accuracy-report.md) for failure analysis and the [setup guide](setup-guide.md) for further testing.

## AI assistance

ChatGPT assisted with the improved workflow JSON, JavaScript validation, prompt engineering, documentation and isolated logic tests. The actual model benchmark was executed in n8n and its recorded results are included separately. Review and understand the implementation before deployment.
