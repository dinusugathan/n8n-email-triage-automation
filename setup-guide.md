# Setup and validation guide

## Import and run

1. Download [email-triage-workflow.json](email-triage-workflow.json) using GitHub's Download raw file action.
2. Create a new n8n workflow and choose Import from File. No Gmail credential is required.
3. Select your OpenAI/Gateway credential in **OpenAI Chat Model**. The recorded benchmark used gpt-6-luna; use a compatible model if unavailable. If your n8n version rejects the empty builtInTools setting, remove it from the model node parameters.
4. Create or select a Data Table named **Records** with four string columns: sender, company, request_type, urgency.
5. In **Save All Results**, select Records instead of the placeholder table ID. Confirm Row → Insert and the four field mappings.
6. Create a second Data Table named **Deduplicated Records** with nine string columns: message_id, sender, company, subject, fingerprint, request_type, urgency, decision, reason. Select this same table in **Skip Existing Rows** and **Save Triage Row**. Confirm Row → If Row Does Not Exist, ANY condition, message_id equals incoming ID OR fingerprint equals incoming fingerprint, then Row → Insert with all nine mappings.
7. Execute **Run 20 Sample Emails**. Inspect **Evaluate All 20** for complete_test=true, emails=20, valid_model_outputs=20 and the original and proposed business label scores. Inspect Records for 20 additional rows. On an empty Deduplicated Records table, expect 19 unique rows. Run again: Records should gain another 20, but Deduplicated Records should gain zero. These are expected counts, not measured results.

## Expected behaviour

All 20 samples reach classification, including duplicate sample 11, unknown client sample 12, suspicious instruction sample 13 and ambiguous sample 14. The code preserves their review/duplicate decisions in execution output. The four-column table intentionally contains all extracted rows. Repeating the run appends another 20; use a dedicated demo table or compare row counts before and after. The separate deduplicated branch filters the batch duplicate and missing keys, then checks prior IDs or fingerprints. Review rows remain marked Review; they are not tickets.

The reference labels are not sent to the model. Sample 17 has an original Ambiguous label and a separately documented proposed Billing label.

## Scope and limitations

This is a sample-only assessment demo. Gmail polling and live safety gating were removed. Persistent duplicate lookup and insertion were restored for the sample-only workflow. Lookup and insertion are separate operations, so concurrent runs can race; sequential repeat tests are required. The classifier has no action tools, and no tickets are created. SHA-256 and message ID checks still identify in-batch duplicates. A production implementation requires trusted identity verification, a safety gate, atomic persistent duplicate prevention, human review and testing on unseen messages.

The recorded results in [accuracy-report.md](accuracy-report.md) and [test-results.csv](test-results.csv) are from execution 33, before this simplification. The benchmark code and prompt are unchanged, but the new export, both table insertions and the sequential duplicate check require fresh executions. Do not present historical scores as a new run.

## AI disclosure

ChatGPT assisted with workflow code, prompt, evaluation, documentation and structural checks. The actual model benchmark was run in n8n. Earlier isolated JavaScript checks used mocked model output and a fingerprint stand-in.

Fixture source: https://github.com/dinusugathan/email-triage-automation/tree/main/samples
