# V2 test results

Run: n8n execution 33 of `Email Triage V2 - Hybrid AI and Safety`, started from the manual trigger. The 20 embedded sample emails went through the real model (`gpt-6-luna`). Status: success. 20 of 20 model outputs were valid.

| Scored against | Sender | Company | Request type | Urgency | Fields correct | Emails fully correct |
|---|---|---|---|---|---|---|
| Original labels (`expected`) | 20 | 20 | 19 | 20 | 79/80 | 19/20 |
| Proposed business labels (`business_expected`) | 20 | 20 | 20 | 20 | 80/80 | 20/20 |

The one miss against the original labels is sample 17 ("Payment question. Please check the payment. Not urgent."). The model returned Billing, the original label is Ambiguous. The proposed business label is Billing. Sample 17 is the only difference between the two label sets.

## Decisions
| Decision | Count | Samples |
|---|---|---|
| Candidate | 16 | 01-10, 15-20 |
| Review | 3 | 12 (unknown client), 13 (suspicious instruction), 14 (ambiguous request) |
| Duplicate | 1 | 11 (repeat of 01, batch duplicate) |

## Compared with V1
V1 scored sender 20/20, request type 19/20, urgency 18/20, company 1/20 exact. The V2 company field comes from a domain lookup in code, not the model. The V2 prompt rules were written with these samples in view, so the urgency gain is not independent evidence.

## What was not tested
- The Gmail trigger has not been exercised with a real email.
- Sample runs end at the scoring node. The duplicate lookup (`Skip Existing Rows`) and the table insert were not run live, and `Email Triage V2` is empty.
- The safety-reject branch (`Record Safety Rejection`) was not reached. Sample 13 was flagged by the code check but still sent to the model, because sample runs always call it.
- One run per email. Model variability was not measured.
- The 20 samples were written alongside the rules, so this is a demonstration, not an independent accuracy study.
