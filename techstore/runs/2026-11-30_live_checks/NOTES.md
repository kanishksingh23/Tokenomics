# Live checks before the final run (2026-11-30)

Rows 10 and 11 of `../PENDING_CREDITS.md`, approved by Kanishk on 2026-11-30. All on the
64 **dev** questions; no test question was used. Prices re-checked the same day against
developers.openai.com/api/docs/pricing: unchanged, `PRICING_AS_OF` moved to 2026-11-30.
`check_setup.py --ping` passed (< $0.001).

**Row 5 (response cache on the repeat set) was not run.** The pre-registration
(`docs/evaluation_protocol.md` §6.3, item 5) makes it part of the final evaluation: it asks 12
frozen test questions and their 36 variants. It runs with the final run, on the team's go-ahead.

## Row 10: model routing, live (`auto.jsonl`)

`python cli.py --model auto --batch data/questions_dev.jsonl --out runs/2026-11-30_live_checks/auto.jsonl`
(today's defaults: short prompt, adaptive context 0.25, `verbosity=low`, FAQ shortcut on).

| | Live (today) | Replay prediction (`../2026-11-26_routing/replay.txt`, combo) |
|---|---|---|
| Cost, 64 questions | **$0.0121** | $0.0104 (no FAQ in the replay) |
| Answered by | 59 Luna, **2 escalated to Sol**, 3 FAQ shortcut ($0) | 63 Luna, 1 to Sol |
| Latency, model answers | p50 **1.86 s**, p90 3.45 s | p50 1.89 s, p90 3.12 s |
| Errors | 0 | — |
| Quality | **64 correct** (AI draft grades, 3 flagged for a human) | 63 correct, 1 partial |

- **Both escalations** (q048, q053) fired on `refusal_then_answer` (0.8): Luna opened with a refusal
  line, then answered anyway. Rubric rule 4 caps such an answer at partial, so escalating was right.
  Each cost about $0.0017–0.0019, including the discarded Luna attempt (~$0.00008).
- **The escalation path works end to end:** both calls' costs and tokens are added up, the
  discarded answer is kept (`first_answer`), and Langfuse groups the run under session `auto`.
- **Quality:** `quality_check.py` against the graded `../2026-11-25_credit_checks/luna_combo`: 32
  answers unchanged (inherit the grade), 32 changed. That's about what run-to-run noise predicts for
  Luna (45%). The changed answers were graded blind by two AI graders (Claude helper agents, 16 each,
  rubric of Tokenomics.md §7, no access to earlier grades): **all 32 correct**. Not fully confident
  (correct, but a second grader might say partial): q029 (EMI interest refund not stated), q035
  (404 cause; a sandbox token was not mentioned), q061 (authenticator-app option not mentioned).
  These are **drafts, not human-confirmed**.
- **Versus always-Luna** (`luna_combo`: 62 correct, 2 partial, $0.0085): routing paid $0.0036 more
  for 2 more fully correct answers. Cost per correct answer: $0.000189 vs $0.000137. Versus
  always-Sol with the same techniques (`sol_combo`, $0.1242): **−90%**.

Files: `auto.jsonl` (answers), `auto.check.csv` (verdict per question), `auto.judge.md` /
`auto.judge.csv` (graded changed answers).

## Row 11: Flex, live

`python cli.py --service-tier flex --model gpt-6-luna --no-faq "Is delivery free?"`

- Accepted. 606 + 52 tokens, **$0.000043**: exactly half the standard price ($0.0000866).
- **Latency 9.8 s** against Luna's 1.9 s median on the standard tier: Flex trades speed for price, as
  documented. Fine for offline work, not for a live chat.
- The answer was correct (free above ₹999, ₹79 below).

## Row 11: Batch API, live (`batch_luna.jsonl`)

`python batch_run.py start --model gpt-6-luna --batch data/questions_dev.jsonl --out runs/2026-11-30_live_checks/batch_luna.jsonl`

- **The input file was accepted:** 61 requests (3 answered by the FAQ shortcut) submitted as batch
  `batch_6b0d03bbb1388190ae2d2e87a74a6256`, 192 KB, estimated $0.0051 at batch prices.
- **Completed in about 45 minutes** (submitted 10:34, completed 11:19), **0 failed**. `collect` matched
  all 61 answers by id (they come back in any order); 0 errors, 0 empty, all `finish_reason=stop`.
- **Billed at exactly half:** **$0.0043** at batch prices against $0.0085 at standard prices for
  the same tokens; every one of the 61 answers is priced at the batch tier (`service_tier=batch`),
  the 3 FAQ answers cost nothing. Tokens: 40,930 in, 8,663 out (5,062 of them hidden reasoning).
- **Same quality as a live Luna run:** against the graded `luna_combo` (62 correct, 2 partial), 33
  answers unchanged, 31 changed; the changed ones graded blind by two AI graders (same method as
  above). Final: **60 correct, 4 partial, 0 wrong**. The difference is within Luna's run-to-run noise
  (±1–2 answers). Three partials are Luna opening with a refusal line and then answering (q048,
  q049, q053; rubric rule 4); q052 keeps its earlier partial. **q048 and q053 are exactly the two
  questions live routing escalated to Sol today**, so the router caught the right answers.
  Not fully confident: q017, q029, q035 (drafts, not human-confirmed).
- **Latency is not meaningful** in a batch (time spent queued), so a batch cannot measure the
  response-time endpoints of the pre-registration: the final run should be live.

Files: `batch_luna.jsonl` (answers), `batch_luna.check.csv`, `batch_luna.judge.md` / `.judge.csv`,
`batch_luna.batch_state.json` (the run's state, incl. each request) and the submitted input file
`batch_luna.r1.gpt-6-luna.input.jsonl`.

## Spend today

≈ **$0.017**: routing $0.0121, batch $0.0043, Flex $0.00004, setup ping < $0.001.

## Human check of the AI grades (Rahul, 2026-11-30)

The 8 AI grades marked "not fully confident" or "needs a human" (q017, q029 ×2, q035 ×2, q048, q049,
q061) were graded blind by Rahul on a shared grading page: answers shuffled, labelled only "answer
A/B", costs and run names hidden. Results in `human_review.csv`.

- **6 of 8 agree:** Rahul confirmed "correct" on every answer the AI had marked correct but not
  confident. Those six are now human-confirmed.
- **q048 and q049 (batch, Luna only):** the AI said partial (rubric rule 4: the reply opens with
  the refusal line, then answers); Rahul said correct. The cause was ours: **the grading page listed
  rules 1–3 but not rule 4**, and rule 2 ("style does not change the verdict") pointed the other
  way. The team (Kanishk) decided on 2026-11-30 that both are partial under rule 4 as written;
  `human_review.csv` keeps Rahul's original verdict next to the final one.
- **Fix:** both grading pages (`grading_hosted.py`, `grading_view.py`) now state rule 4 with the
  washing-machine example, so human and AI graders work from the same rubric in the final grading.
- With routing on, neither answer reaches a customer as graded: q048 was escalated to Sol (clean
  answer), and on q049 Luna answered without the refusal line in the routing run.
- Lesson for the final run: give every grader the full rubric (all four rules) before grading, so
  the κ ≥ 0.6 check measures the AI grader, not differences in instructions.
