# Final run (2026-12-01)

The confirmatory run of the pre-registration (`docs/evaluation_protocol.md`, registered
2026-11-30 in commit `14487af`). Go-ahead by Kanishk on 2026-12-01. Results: `results.md`.

## What was run

- **Commit:** `14487af` (in `COMMIT`); the working tree was clean, nothing changed between
  registration and the run.
- **Pre-flight (§4.1):** `validate_data.py` passed (test-set fingerprint matches);
  `check_setup.py --ping` passed; the response cache started empty; `.env` sets only the key,
  base URL, model names, retriever, top-k and Langfuse (nothing that changes an arm).
- **Commands:** `run_final.sh` (arms A0–A3, repeats 1–3, then the cache check). Output files
  `A{0..3}_r{1..3}.jsonl`, `cache_check.jsonl`; console log `run_log.txt`. Langfuse sessions
  `final-<arm>-r<k>` and `final-cache`.
- **Totals:** 480 answers (432 arm answers + 48 cache check), **$0.6652**, **0 API errors**, 0
  spending-limit refusals, 0 cut-off answers.

| | r1 | r2 | r3 |
|---|---|---|---|
| A0 baseline | $0.1029 | $0.0955 | $0.0939 |
| A1 Sol + techniques | $0.0791 | $0.0748 | $0.0749 |
| A2 Luna + techniques | $0.0061 | $0.0057 | $0.0059 |
| A3 Tokenomics | $0.0095 | $0.0116 | $0.0092 |
| Cache check (48 questions) | $0.0961 | | |

## Deviation from the protocol (one, procedural)

**A1 repeat 3 ran out of order.** At 13:54 its process crashed **before the first question**:
loading the embedding model, the `huggingface_hub` library checked huggingface.co for a newer
version, the connection was reset, and after ~17 minutes it gave up (`httpx.ReadError`, see
`run_log.txt`). No API call was made and no answer was produced. The script went on to A2 r3,
A3 r3 and the cache check; A1 r3 was then run at 15:01 the same day with `HF_HUB_OFFLINE=1`
(the same model, loaded from the local copy). Settings, commit and day are unchanged; only the
order differs (§4.2 asks for A0, A1, A2, A3 within each repeat). No arm's answers depend on
another arm's, so this cannot affect any comparison.

A2 r3 also took longer than usual (14:11–14:55) because of the same network trouble at start-up
and while sending traces; its answers' own latencies are normal (p50 2.3 s, max 4.9 s), and
latency is measured per call, so the latency endpoint is unaffected.

## Grading

- **AI grades (§5):** all 432 arm answers shuffled together under neutral ids (G001–G432, seed
  20261201) by `make_grading_packs.py`, split into 8 packs of 54 (`grading/pack_*.md`) with the
  full rubric (all four rules). Each pack graded by one Claude helper agent that saw only the
  pack (no arm, model, cost or routing). Grades: `grading/grades_pack_*.csv`. The id → arm key
  was held outside the run folder until grading finished, then saved as `grading/key.json`.
- **AI grades done:** 432 answers, `grading/ai_grades.csv` (merged; per-pack files kept). 75 marked
  not confident. Rule 4 capped no verdict automatically (the graders had applied it already).
- **Analysis with AI grades:** `results_ai.md` (`analyze_final.py`). **Not final:** the AI grades
  count only if they agree with the human joint verdicts on the 72 core answers (κ ≥ 0.6).
- **Human check (§5), done 2026-12-03 (Rahul alone):** his verdicts for all 133 answers came as a
  CSV exported from the grading page (the page had not saved them online), stored unchanged as
  `grading/human_grades_rahul.csv`. `analyze_human.py` → `results_human.md`: κ = 0.10 on the 72
  core answers (< 0.6), so by the registered rule C2 is decided on his verdicts for repeat 1:
  **C2 holds** (d = −0.028, 90% CI −0.056 to 0.000). Final summary: `results.md`.
- **Human check (§5), as set up:** 133 answers (the 72 of repeat 1 of A0 and A3, plus the 61 other
  answers the AI marked not confident), shuffled, blind, on a private grading page
  (built with `grading_hosted.py`, rubric with all four rules). Which ids are which: `grading/human_set.json`.

## Deviation: one human grader saw the AI results before grading

On 2026-12-01, after the AI grading and **before the human check started**, Kanishk was shown
the AI-graded results while discussing the run: the C1/C2 outcome, the per-arm counts, and
question by question which answers the AI marked down and in which arm (A3: t003, t007, t008,
t010, t019, t035; A0: t010; also A1's and A2's misses). The grading page itself is still blind
(no arm, model, cost, routing or AI verdict is shown), but Kanishk may recognise those
questions, so **his grades are not fully independent of the AI's**. If anything this pushes
human-AI agreement up, so κ may be overstated.

Handling (decided by Kanishk, 2026-12-01): **Kanishk withdraws from the human check; Rahul
grades alone.** This departs from §5, which asks both to grade independently and agree joint
verdicts, but a grader who has seen the AI's verdicts is no longer blind, so dropping his grades
keeps the check honest.
- Rahul is not shown any results until he has finished grading, so his grades stay blind to
  the AI's.
- Rahul's verdicts take the place of the "joint human verdicts" everywhere in §5: κ is computed
  between the AI and Rahul on the 72 core answers, and if κ < 0.6, C2 is decided on Rahul's
  verdicts for repeat 1 (A0 vs A3).
- Cost of this change: with one human grader there is no human-human agreement and no second
  opinion on hard cases, so the human check is weaker than registered. The report states this
  as a limitation.

## Response-cache check (§6.3 item 5, C4)

`cache_check.jsonl`: the 12 test questions behind the repeat set, then their 36 variants, Sol,
`--cache` (FAQ on, as in `PENDING_CREDITS.md` row 5). The 4 "same" hits and the 1 "different"
hit were graded blind by one Claude helper agent (`grading/cache_pack.md`, `cache_grades.csv`).

- **Reuse on the 24 `same` variants: 4 (17%)**, all graded correct (r002, r011, r013, r014,
  similarity 0.91–0.95). 19 missed (closest 0.34–0.88, threshold 0.88); 1 was skipped as personal
  or time-varying (r023).
- **False hits on the 12 `different` variants: 1, so C4 fails.** r021 asks about an **HDMI**
  cable; the cache matched it (similarity 0.928) to t018, the same sentence with **type-C**, and
  served the USB-C answer ("enable USB-C power delivery…"). HDMI carries no power, so the answer
  is wrong for this customer (graded wrong). The cache's safety checks require identical numbers,
  amounts, dates, emails and product names and no negation flip (`tokenomics/response_cache.py`);
  "HDMI" vs "type c" is none of these, so nothing stopped the match. Fixing this now would change
  the system after the result, so it is reported as found; any fix is future work.
- The 11 other `different` variants were all answered fresh (correct behaviour).
