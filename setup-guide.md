# Setup and validation guide

## Import and manual benchmark
1. Download [email-triage-workflow.json](email-triage-workflow.json) using GitHub's Download raw file action. This is native n8n editor JSON.
2. Create a new n8n workflow, choose the three-dot menu → Import from File and select the JSON. Leave unpublished.
3. Open OpenAI Chat Model and select your existing Gateway credits/OpenAI credential. The recorded benchmark used gpt-6-luna; select a compatible available model if needed. The latest export includes an empty builtInTools setting; if your n8n version rejects it, remove that property from the model node parameters and re-import.
4. Configure **Save All Results** as described below. Execute **Run 20 Sample Emails**, not New Email. The manual path appends 20 rows to Records and bypasses the live-only table. Configure live nodes if required for execution. Keep unpublished.
5. Inspect **Evaluate All 20**: complete_test=true, emails=20, valid_model_outputs=20, and original_labels.matches/all_fields_correct. Save the actual execution JSON/screenshot. The report contains per-email extracted values, expected values and wrong fields. It also scores a separate proposed business label for sample 17 (Billing rather than Ambiguous). The original baseline is preserved, not silently relabelled.

## Results table setup (required for both modes)
Create or select an n8n Data Table named **Records** with four string columns:

- sender
- company
- request_type
- urgency

Open **Save All Results**, select Records (replacing the public placeholder ID), confirm Row → Insert and map all four fields to their corresponding incoming JSON values. Run the 20 samples and inspect Records for 20 additional rows, including duplicates and review cases. Each repeated run appends another 20; the table does not store source, execution ID, or decision, so use a fresh demo table or compare row counts before and after a run. Live emails also write here; skipped classifications are blank. Use the separate live-only table for deduplicated operational records, not Records.

## Live setup
Create a NEW n8n Data Table named Email Triage V2 with nine string columns:
- message_id
- sender
- company
- subject
- fingerprint
- request_type
- urgency
- decision
- reason
Select the same table in **Skip Existing Rows** and **Save Triage Row**; replace placeholder IDs, refresh mappings, and verify the two filter keys. First node: Row → If Row Does Not Exist, ANY condition, message_id or fingerprint equals incoming value. Second: Insert with nine fields. Connect your Gmail credential in New Email. Create the Gmail label triage-demo and apply only to authorized test messages. The trigger is scoped to this label and unread inbox messages. Before publishing, deactivate any older workflow that monitors the same inbox to avoid double ingestion. Do not use real client emails without approval for model processing.

## Changes and limits
- Sender is read from the provider address; company uses a fictional fixed registry, not an LLM guess. This is provisional domain mapping, not authentication. Production needs verified CRM contact and trusted provider authentication.
- SHA-256 plus message ID flags duplicates within a batch. The Data Table rowNotExists operation skips prior matching IDs or fingerprints across runs. Lookup then insert is NOT atomic; concurrent executions can race. Real ticket creation requires unique constraints and atomic idempotency in a transactional database. Do not delete historical dedup rows without a retention design.
- Unknown clients, suspicious instructions, missing content, oversized content and batch duplicates skip the LLM in live mode. All finalized rows are appended to Records, including missing-key and duplicate rows; reasons and decisions remain in execution output rather than the four-column table. Only review/candidate rows with valid keys and no prior match can enter the live-only table. The persistent duplicate filter runs after classification, so a repeat may still incur model usage. No tickets are created.
- LLM receives subject and body only, not registry or credentials. No tool access. Output enums and code validation reject malformed classifications; ambiguous items require review. Pattern screening is not comprehensive; human approval and restricted downstream permissions remain necessary. Model execution errors that stop the workflow create no candidate; inspect failed executions.
- Manual mode deliberately classifies all 20 synthetic records, including blocked examples, for comparable accuracy. Sample content was reconstructed from the published fixture definitions; labels fetched from the original expected.csv. Fixture source: https://github.com/dinusugathan/email-triage-automation/tree/main/samples .
- The V2 manual benchmark has since been completed in n8n (execution 33); see [V2 accuracy report](accuracy-report.md) and [V2 results](test-results.csv). Provider polling, the live rejection branch, live table persistence and the latest four-column Records insertion remain unverified. After the next run, verify 20 additional rows in Records and the score report. Repeat the manual test at least three times, use an independent dataset, and verify live duplicate, unknown, harmful, missing-body and model-error cases. Restrict execution-log retention because email contents may be retained. Candidate is NOT authorization for a ticket.

## AI disclosure
ChatGPT generated the V2 JSON, JavaScript, prompt and guide. Isolated logic checks used a deterministic fingerprint stand-in and mock model responses; they are not real model results. Review and run the workflow yourself before submitting. The published results cover the current hybrid workflow only.

References: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.datatable/rows/ and https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.gmailtrigger/ .
