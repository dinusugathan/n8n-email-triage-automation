# Setup and validation guide

1. Import email-triage-workflow.json into n8n. The workflow is inactive and includes 20 fictional fixtures; there is no live mailbox trigger or ticket action.
2. Select your OpenAI credential and compatible model. Historical run used gpt-6-luna.
3. Create a Google spreadsheet with two tabs and exact row-1 headers:
   - Records: sender, company, request_type, urgency, message_id, fingerprint, decision
   - Blocked - Manual Review: sender, company, subject, reason, message_id, fingerprint
4. In all three Google Sheets nodes select your credential and spreadsheet (replace YOUR_GOOGLE_SHEET_ID). Select the named tabs and refresh mappings if needed. Use RAW cell format in both write nodes. Get Existing Records must have Execute Once and Always Output Data enabled; keep Always Output Data disabled for Skip Existing Rows.
5. Run with empty tabs. Expected: 20 normalized, 19 on Safety Gate true, 1 false (sample 13). Evaluate Classified Emails scores only 19 model-eligible samples. Filter Duplicate Or Missing Key drops sample 11, then Skip Existing Rows checks message ID OR fingerprint against the sheet. Expect 18 Records rows and 1 blocked row. Blocked row is upserted by message ID; repeated content with different IDs can produce additional blocked review entries.
6. Run again: expect no additional Records rows and the same blocked row updated. These are expected, not new runtime-verified results.

The existing submission sheet was separately verified to contain 18 and 1 rows. This repo version was reconstructed from the prior export and documented configuration; reimport and rerun to confirm compatibility. The historical benchmark and CSV are unchanged. Records can include Review status; a real ticket action must only follow verified CRM identity and a separate Candidate-only final gate. Keep raw email text untrusted. No production accuracy or concurrency guarantee is made.
