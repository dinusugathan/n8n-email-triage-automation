# V2 import and validation

## Import and manual benchmark
1. Download [workflow.v2.json](workflow.v2.json) using GitHub's Download raw file action. This is native n8n editor JSON; the original workflow.workflow.ts is the V1 SDK baseline.
2. Create a new n8n workflow, choose the three-dot menu → Import from File and select the JSON. Leave unpublished.
3. Open OpenAI Chat Model and select your existing Gateway credits/OpenAI credential. The model is the V1 value gpt-6-luna; select a compatible available model if needed.
4. Execute **Run 20 Sample Emails**, not New Email. The manual path uses synthetic fixtures and bypasses live storage. If your instance requires all nodes configured before execution, configure the live nodes below, but keep the workflow unpublished.
5. Inspect **Evaluate All 20**: complete_test=true, emails=20, valid_model_outputs=20, and original_labels.matches/all_fields_correct. Save the actual execution JSON/screenshot. The report contains per-email extracted values, expected values and wrong fields. It also scores a separate proposed business label for sample 17 (Billing rather than Ambiguous). The original baseline is preserved, not silently relabelled.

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
Select the same table in **Skip Existing Rows** and **Save Triage Row**; replace placeholder IDs, refresh mappings, and verify the two filter keys. First node: Row → If Row Does Not Exist, ANY condition, message_id or fingerprint equals incoming value. Second: Insert with nine fields. Connect your Gmail credential in New Email. Create the Gmail label triage-demo and apply only to authorized test messages. The trigger is scoped to this label and unread inbox messages. Before publishing V2, deactivate V1 to avoid double ingestion. Do not use real client emails without approval for model processing.

## Changes and limits
- Sender is read from the provider address; company uses a fictional fixed registry, not an LLM guess. This is provisional domain mapping, not authentication. Production needs verified CRM contact and trusted provider authentication.
- SHA-256 plus message ID flags duplicates within a batch. The Data Table rowNotExists operation skips prior matching IDs or fingerprints across runs. Lookup then insert is NOT atomic; concurrent executions can race. Real ticket creation requires unique constraints and atomic idempotency in a transactional database. Do not delete historical dedup rows without a retention design.
- Unknown clients, suspicious instructions, missing content, oversized content and batch duplicates skip the LLM in live mode. Review rows with valid keys are stored with Review status; missing-key rows and duplicates remain visible upstream in execution logs only. The persistent duplicate filter runs after classification, so a repeat may still incur model usage. No tickets are created.
- LLM receives subject and body only, not registry or credentials. No tool access. Output enums and code validation reject malformed classifications; ambiguous items require review. Pattern screening is not comprehensive; human approval and restricted downstream permissions remain necessary. Model execution errors that stop the workflow create no candidate; inspect failed executions.
- Manual mode deliberately classifies all 20 synthetic records, including blocked examples, for comparable accuracy. Sample content was reconstructed from the published fixture definitions; labels fetched from the original expected.csv. Fixture source: https://github.com/dinusugathan/email-triage-automation/tree/main/samples .
- The V2 manual benchmark has since been completed in n8n (execution 33); see [V2 accuracy report](ACCURACY.v2.md) and [V2 results](results.v2.csv). Provider polling, the live rejection branch and Data Table persistence remain untested. Repeat the manual test at least three times, use an independent dataset, and verify live duplicate, unknown, harmful, missing-body and model-error cases. Restrict execution-log retention because email contents may be retained. Candidate is NOT authorization for a ticket.

## AI disclosure
ChatGPT generated the V2 JSON, JavaScript, prompt and guide. Isolated logic checks used a deterministic fingerprint stand-in and mock model responses; they are not real model results. Review and run the workflow yourself before submitting. The original V1 workflow source is retained; published test results now cover V2 only.

References: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.datatable/rows/ and https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.gmailtrigger/ .
