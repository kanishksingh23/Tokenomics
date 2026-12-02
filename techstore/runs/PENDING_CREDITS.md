# Tests waiting for OpenAI credit

**Update 2026-11-25:** new key; rows 1–4 and 6–9 done (≈ $1.50), results in `2026-11-25_credit_checks/NOTES.md`. Row 5 waits for Rahul's repeat-traffic set.

OpenAI credit ran out (found 2026-11-17; ≈ $0.57 recorded spend, the $50 grant most likely
expired). Everything below is built and ready; it only needs real model calls.
**Add each new item here the moment it is built.** Tick it off with the run folder when done.

Before the first run: `python check_setup.py --ping` (catches key, model-id and parameter
problems for under $0.001).

| # | Test | Why | Command(s) | Est. cost | Done |
|---|---|---|---|---|---|
| 1 | **`verbosity` support check** | Does GPT-6 accept OpenAI's built-in length setting? It saves the 55 input tokens the concise rule costs. | `python cli.py --verbosity low "Is delivery free?"` (Luna and Sol) | < $0.01 | ✅ 2026-11-25: accepted by both; see `2026-11-25_credit_checks/` |
| 2 | **Run-to-run variation** | How many answers change by chance alone, with nothing changed (GPT-6 rejects temperature). Tells us how much of an experiment's "changed" answers is noise. | `python cli.py --batch data/questions_dev.jsonl --out runs/<date>_variation/sol_rerun.jsonl --model gpt-6.1-sol` and the same with `--model gpt-6-luna` | ≈ $0.18 | ✅ 2026-11-25: Sol 30%, Luna 45% of answers change by chance |
| 3 | **Answer-length control** (technique 3) | Do concise answers cut output tokens by more than the rule adds (55 input tokens)? | Sol and Luna, short prompt, `--answer-length concise`; if #1 passes, also `--verbosity low` | ≈ $0.16 (×2 with verbosity) | ✅ 2026-11-25: concise rule −0.5% (drop); `verbosity=low` −5.5% Sol, 64/64 (adopt) |
| 4 | Sol `reasoning_effort=low` (technique 2) | Optional: Sol thinks only ~6 tokens per question, so little to gain | `--model gpt-6.1-sol --reasoning-effort low` | ≈ $0.15 | ✅ 2026-11-25: −0.5%, not worth it |
| 5 | **Response cache on repeat traffic** (technique 7) | Real reuse rate and whether reused answers stay correct. Needs a "repeat traffic" set (rephrasings of ~12 test questions, written by Rahul). | `python cli.py --cache --batch <repeat_traffic>.jsonl --out runs/<date>_cache/sol_cache.jsonl --model gpt-6.1-sol` | ≈ $0.10 | ✅ 2026-12-01, in the final run: 4 of 24 rephrasings reused (all correct), **1 false hit** of 12 look-alikes (HDMI → USB-C answer), so C4 fails; see `2026-12-01_final/NOTES.md` |
| 6 | **Conversation memory quality** (technique 9) | Does shrinking older turns lose context? Compare each mode's answers per turn with `off`; record the real cost of summary calls. | `python cli.py --conversations data/conversations_dev.jsonl --memory <off/window/facts/summary> --out runs/<date>_memory/sol_<mode>.jsonl` (4 runs) | ≈ $0.45 | ✅ 2026-11-25: no context lost; no saving on 4–6-turn chats |
| 7 | **How caching behaves in our API** (technique 10) | Docs cover the Responses API only. In Chat Completions: is caching on by default, which usage fields report `cached_tokens` / `cache_write_tokens`, and is a write billed when never reused? Decides which simulator column is real. | Send one 1,500-token prompt twice within a minute (Sol); print the full `usage` of both responses | < $0.01 | ✅ 2026-11-25: on by default; writes reported (billed column is real) |
| 8 | **Validate the caching simulator + quality of the cache layout** | Do real cached/written tokens match `prompt_cache_sim.py`? Does moving documents into the user message change answer quality? | One 13-turn chat with `--layout cache` and one classic (`--conversations`), then `quality_check.py` per turn | ≈ $0.25 | ✅ 2026-11-25: simulator within 1%; cache layout −26.5% and 26/26 vs 23/26 |
| 9 | **Adaptive context** (technique 5) | Do answers stay correct with fewer documents (3.4 instead of 4 per question)? | `python cli.py --batch data/questions_dev.jsonl --context-margin 0.25 --out runs/<date>_context/sol_adaptive.jsonl --model gpt-6.1-sol` (and Luna), then `quality_check.py` against the baseline | ≈ $0.17 | ✅ 2026-11-25: −12.4%, Sol 64/64 (adopt) |
| 10 | **Model routing, live** (technique 14) | The replay used answers from earlier runs; a live `--model auto` run checks the same behaviour end to end (escalation path, both costs added, latency). Sol is called only for escalated questions. | `python cli.py --model auto --batch data/questions_dev.jsonl --out runs/<date>_routing/auto.jsonl`, then `quality_check.py` against `luna_combo` | ≈ $0.02 | ✅ 2026-11-30: $0.0121; 59 Luna, 2 escalated, 3 FAQ; 0 errors; p50 1.86 s; 64 correct (AI drafts); see `2026-11-30_live_checks/` |
| 11 | **Batch API and Flex, live** (technique 11) | Mock runs follow the documented formats, but only a real batch proves the file is accepted, the answers come back, and the bill is half. Run on Luna (cheapest). | `python batch_run.py start --batch data/questions_dev.jsonl --out runs/<date>_batch/luna.jsonl --model gpt-6-luna`, then `status` / `collect`; compare its `cost_usd` with the Usage page. Flex: `python cli.py --service-tier flex --model gpt-6-luna "Is delivery free?"` | < $0.01 | ✅ 2026-11-30: batch accepted, done in ~45 min, 0 failed, **$0.0043 vs $0.0085** (exactly half), 60 correct + 4 partial (within noise); Flex half price, 9.8 s |

Then run `quality_check.py` against the graded baseline for each, and record the result in the
run folder's NOTES.md and in `Tokenomics.md` §10.

## Later (built when we reach them)

- Each new technique: one 64-question run on Sol and one on Luna (≈ $0.18 per technique).
- Hosted open-weight model (routing stage): free Groq key, ≈ $0.003 per 64 questions.
- ~~**Final proof** on the 36 test questions~~: ✅ done 2026-12-01, $0.67 (run live, because the
  protocol reports response times). Results: `2026-12-01_final/results.md`.
