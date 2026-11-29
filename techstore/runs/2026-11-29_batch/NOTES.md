# Technique 11: Batch API and Flex (2026-11-29)

Built and tested in mock mode; no API credit used. Live check: `../PENDING_CREDITS.md` row 11.

## What OpenAI's docs say (developers.openai.com, read 2026-11-29)

- **Batch API:** a JSONL file of requests (`custom_id`, `method`, `url`, `body`), one model per
  file, up to 50,000 requests and 200 MB, completion window `24h` only. Results come back in any
  order (match on `custom_id`); failures go to a separate error file. At expiry, finished requests
  are returned and billed. Batch jobs don't count against normal per-minute rate limits, but have
  their own per-model queue limit.
- **Price:** exactly half of Standard in every column, including cached input and cache writes:
  GPT-6.1 Sol $1.00 / $5.00 / $0.05 (input / output / cached), GPT-6 Luna $0.05 / $0.25 / $0.005.
- **Flex:** a normal request with `service_tier="flex"`, priced at Batch rates; slower, and may be
  refused at busy times (HTTP 429, not charged). Available for Sol and Luna; OpenAI is winding the
  beta down and won't add it to new models.
- Not stated: whether batch answers are identical in quality to live ones.

## What was built

| Piece | What it does |
|---|---|
| `tokenomics/pricing.py` | `price(..., tier=)`: batch and flex at 0.5x; an unknown tier is refused (a priority tier costs more) |
| `tokenomics/batch.py` | Builds GPT-6-safe request bodies (`max_completion_tokens`, no temperature), writes and checks batch files, submits, reads results by `custom_id` including the error file; a mock batch service for tests |
| `techstore/batch_run.py` | `start` runs the whole pipeline but keeps each request (FAQ answers need no batch), checks the daily spending cap for the whole round, submits one file per model; `status`, `collect` (routing escalations go out as round 2), `cancel` |
| `agent.py` | Deferred mode for batch runs; `complete_deferred` / `complete_escalation` apply a batch answer exactly as a live one (same routing checks); every answer records `cost_usd` and `cost_usd_standard`; Flex with fallback to Standard |
| Gateway | Passes `service_tier` through and bills the tier OpenAI reports |

## Mock results (64 dev questions)

| Run | Sent in the batch | FAQ (no call) | Cost at standard prices | Cost in the batch |
|---|---|---|---|---|
| Sol | 61 | 3 | $0.1385 | **$0.0692** |
| Routing (`--model auto`) | 61 to Luna | 3 | $0.0069 | $0.0035 |

Mock answers are stand-ins, so these show the accounting, not answer quality.

## Notes

- **Batch results have no per-request latency** (`latency_ms` = 0) and are **not traced in
  Langfuse**, because no live call happens.
- The final benchmark may run as a batch to halve its bill. Its reported costs still use
  `cost_usd_standard`, as the pre-registration requires.
- The gateway doesn't proxy the Batch API: it is an offline tool, not part of live traffic.
