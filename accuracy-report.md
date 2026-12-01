# Accuracy report and failure analysis

## Historical benchmark (execution 33, before the safety gate)
20 samples reached the real model (gpt-6-luna), 20 valid model outputs. Original labels: sender 20/20, company 20/20, request type 19/20, urgency 20/20; 79/80 fields (98.75%), 19/20 fully correct records (95%). Proposed business labels: 80/80 fields, 20/20 records; this is not an independent benchmark. Sample 17 returned Billing instead of original Ambiguous; the proposed business label is Billing. Prompt was developed with the fixtures in view. Historical decisions: 16 Candidate, 3 Review, 1 Duplicate.

## Updated safety/storage evidence (1 December 2026)
The submission Google Sheet was inspected: Records contains 18 rows with 18 distinct IDs and fingerprints; Blocked - Manual Review contains sample 13, with reason "suspicious instruction". Sample 11 is absent from both tabs. The configured gate is intended to send 19 emails to classification and one to manual review, then exclude the batch duplicate before appending. Unknown client and ambiguous requests remain Review records; no tickets are created. Spreadsheet contents do not independently prove model calls or repeated-run behavior.

## Remaining limitations
- The new repository JSON reconstructs the documented changes; it has not been imported and executed end-to-end. Re-run classification on 19 allowed samples, and report its accuracy separately from execution 33.
- Verify a second run adds no rows to either tab. Google Sheets lookup and append are separate operations.
- Paraphrased requests may not match the fingerprint; regex screening misses novel attacks. CRM identity verification and a final Candidate-only ticket gate are required before production.
- Validate on unseen, anonymized emails; measure model variability.
