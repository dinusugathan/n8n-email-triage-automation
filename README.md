# n8n Email Triage Automation

## V2 — improved importable workflow

**Start here:** [Native n8n JSON](workflow.v2.json) · [Setup and retest instructions](V2_SETUP.md) · [Isolated logic checks](V2_LOGIC_TESTS.txt).

V2 adds deterministic company lookup, an improved model prompt, batch and persistent duplicate checks, safety routing, output validation and a manual 20-email benchmark. V2 live accuracy and n8n runtime/import compatibility are not yet verified. The original V1 source and results below are preserved.

## V1 — original baseline

An n8n workflow that receives emails and extracts sender, company, request type and urgency into an n8n Data Table.

Workflow: **Email Request Extraction to Table** (unpublished draft).

## Nodes
1. **New Email** (Gmail Trigger v1.4): polls every minute for unread messages, `simple: false` so the full body is returned. Output used: `id`, `subject`, `text`, `from.text`, `from.value[0].address`.
2. **Extract Request Details** (Information Extractor v1.2): builds the text `Subject / From / body` and extracts `company`, `request_type`, `urgency` against a manual JSON schema (see `PROMPT.md`).
3. **OpenAI Chat Model** (sub-node, v1.3): model `gpt-6-luna`, via n8n Gateway credits (or your own OpenAI key).
4. **Save to Table** (Data Table v1.1, row insert): writes `message_id`, `sender`, `subject`, `company`, `request_type`, `urgency` to the `Email Requests` table. `message_id`, `sender` and `subject` come from the trigger; the other three from the extractor.

## Data table `Email Requests` (all string columns)
`message_id`, `sender`, `company`, `request_type`, `urgency`, `subject`

## Files
- `workflow.workflow.ts`: workflow source (n8n workflow SDK, TypeScript; not n8n editor JSON)
- `PROMPT.md`: system prompt and extraction schema
- `results.csv`: per-email results vs expected
- `ACCURACY.md`: accuracy summary and limits

## Known limitations
- Does not mark emails read or deduplicate; Gmail polling can occasionally return an email twice.
- Processes every unread email; no label/sender filter.
- Company is a model guess from signature/domain, not a registry lookup.
