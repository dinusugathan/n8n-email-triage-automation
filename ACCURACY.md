# Test accuracy

Test set: the 20 synthetic emails in `samples/` of dinusugathan/email-triage-automation, compared with that repo's `expected.csv`.
Each email was injected as the Gmail Trigger output and run live (real model, real data table insert). 20/20 executions succeeded.

| Field | Matches | Notes |
|---|---|---|
| sender | 20/20 | taken from the email header |
| request_type | 19/20 | miss: 17 (Billing, expected Ambiguous) |
| urgency | 18/20 | misses: 08 (Normal, expected Low), 09 (High, expected Normal) |
| company | 1/20 exact | model infers "Atlas"/"Cedar"/"Palm" from the domain; the repo expects "Atlas Trading" etc. from a fixed registry. 12 (Unknown) matches. |

Rows fully correct on request_type and urgency: 17/20.

## Limits
- The samples were authored alongside the repo's rules, so this is a demonstration, not an independent accuracy study.
- Gmail polling was not exercised live; trigger data was injected.
- One run per email; model non-determinism was not measured.
