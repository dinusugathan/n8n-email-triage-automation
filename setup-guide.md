# Setup and validation guide

## Import and run

1. Download [email-triage-workflow.json](email-triage-workflow.json) using GitHub's Download raw file action.
2. Create a new n8n workflow and choose Import from File. No Gmail credential is required.
3. Select your OpenAI/Gateway credential in **OpenAI Chat Model**. The recorded benchmark used gpt-6-luna; use a compatible model if unavailable. If your n8n version rejects the empty builtInTools setting, remove it from the model node parameters.
4. Create or select a Data Table named **Records** with four string columns: sender, company, request_type, urgency.
5. In **Save All Results**, select Records instead of the placeholder table ID. Confirm Row → Insert and the four field mappings.
6. Execute **Run 20 Sample Emails**. Inspect **Evaluate All 20** for complete_test=true, emails=20, valid_model_outputs=20 and the original and proposed business label scores. Inspect Records for 20 additional rows.

## Expected behaviour

All 20 samples reach classification, including duplicate sample 11, unknown client sample 12, suspicious instruction sample 13 and ambiguous sample 14. The code preserves their review/duplicate decisions in execution output. The four-column table intentionally contains all extracted rows. Repeating the run appends another 20; use a dedicated demo table or compare row counts before and after.

The reference labels are not sent to the model. Sample 17 has an original Ambiguous label and a separately documented proposed Billing label.

## Scope and limitations

This is a sample-only assessment demo. Gmail polling, live safety gating, persistent duplicate lookup and live-only insertion were removed. The classifier has no action tools, and no tickets are created. SHA-256 and message ID checks still identify in-batch duplicates. A production implementation requires trusted identity verification, a safety gate, atomic persistent duplicate prevention, human review and testing on unseen messages.

The recorded results in [accuracy-report.md](accuracy-report.md) and [test-results.csv](test-results.csv) are from execution 33, before this simplification. The benchmark code and prompt are unchanged, but the new export and table insertion require a fresh execution. Do not present historical scores as a new run.

## AI disclosure

ChatGPT assisted with workflow code, prompt, evaluation, documentation and structural checks. The actual model benchmark was run in n8n. Earlier isolated JavaScript checks used mocked model output and a fingerprint stand-in.

Fixture source: https://github.com/dinusugathan/email-triage-automation/tree/main/samples
