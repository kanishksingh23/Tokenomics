# Final run: results

The confirmatory run of the pre-registration (`docs/evaluation_protocol.md`, registered
2026-11-30, commit `14487af`). 36 frozen test questions × 4 arms × 3 repeats = 432 answers,
plus the 48-question cache check. Run on 2026-12-01; human check received 2026-12-03.
How it was run, and the two deviations: `NOTES.md`.

Detailed outputs: `results_ai.md` (every analysis on the AI grades, all 3 repeats) and
`results_human.md` (the human check, κ and the C2 decision, every disagreement).

## Decision on the claims

| Claim | Result | Decided on |
|---|---|---|
| **C1** at least 40% cheaper | ✅ **HOLDS**: −89.6% (95% CI 83.5% to 94.2%) | Costs (no grading involved) |
| **C2** quality non-inferior, margin 0.0625 | ✅ **HOLDS**: d = −0.028 (90% CI −0.056 to 0.000) | Human verdicts, repeat 1, because κ < 0.6 (registered rule) |
| C3 routing beats random routing | ❌ Not supported | AI grades (secondary) |
| C4 no wrong saved answers | ❌ Fails: 1 cache false hit; 0 FAQ failures | AI grade of the cache check |

**Headline (both primary claims hold under the registered rules):** on 36 test questions
nobody tuned on, Tokenomics cut the cost of answering by **89.6%** against the always-Sol
baseline, and the human-graded quality drop (−0.028 on a 0–1 score) is within the
pre-registered margin.

**Read the C2 result with these caveats, which the report states next to it:**

1. **The margin is narrow.** The lower end of the interval (−0.056) is close to the margin
   (−0.0625). It rests on 36 paired questions, where A3 lost half a point on 2 (t003, t030).
2. **The AI grades over all 3 repeats are inconclusive** (d = −0.042, 90% CI −0.074 to
   −0.014; `results_ai.md`). The decision differs because the registered fallback uses
   **repeat 1 only**: on repeat 1 the AI grades give exactly the same result as the human ones
   (d = −0.028, same interval). The extra losses the AI saw are in repeats 2 and 3 (among them
   the only wrong answer, t008 in repeat 2). So the switch is not "the human was kinder"; it is
   "repeat 1 had fewer losses than repeats 2 and 3".
3. **One human grader**, not two (deviation 2 in `NOTES.md`): no second opinion on hard cases.
4. **The AI grades are not validated** (κ = 0.10), so every AI-graded number (per-arm counts,
   routing, categories) is secondary and is reported as such.
5. **A3 is measurably slightly worse than the baseline**, under both graders. Non-inferior means
   "no worse than the margin", not "equal".

## Agreement between the AI grader and the human (§5)

- Core 72 answers: **Cohen's κ = 0.10**; raw agreement 86.1%, but 84.6% is expected by chance,
  because almost every answer is "correct" under both graders. κ penalises agreement on such a
  lopsided split heavily, so a high raw agreement can still give a low κ.
- All 133 checked answers: κ = 0.01, raw agreement 72.2%.
- **Where they differ is systematic, not random** (every case: `results_human.md`):
  - **"I don't have information about…" hedges** (t010 IPX4 earbuds, t003 laptop demo): the AI
    marks partial (rubric: "says information is unavailable when the evidence contained it");
    Rahul marks correct.
  - **A needed document missing from the evidence** (t030 damaged-in-transit, t031 bulk return):
    the AI marks correct (rule 3: judge against the evidence given); Rahul marks partial,
    judging against the full knowledge base.
  - **Brevity** (t007 courier without tracking ID, t035 not listing what TechStore sells): AI
    partial, Rahul correct.
  - **t008, repeat 2** (return deadline 8 Oct instead of 9 Oct): AI wrong, Rahul correct. Not in
    repeat 1, so it does not enter the C2 decision.
- Lesson for the report: the rubric's rules 3 and "info unavailable" leave room for two
  reasonable readings; a calibration round on dev answers before grading would have aligned
  them.

## Cost and the other comparisons (AI grades for quality; secondary)

| Arm | Cost per run of 36 | Correct / partial / wrong (108) | Score | Cost per correct | p50 latency |
|---|---|---|---|---|---|
| A0 baseline (Sol, nothing on) | $0.0974 | 105 / 3 / 0 | 0.986 | $0.002784 | 3.52 s |
| A1 Sol + techniques | $0.0763 | 105 / 3 / 0 | 0.986 | $0.002179 | 2.99 s |
| A2 Luna + techniques | $0.0059 | 101 / 7 / 0 | 0.968 | $0.000175 | 2.15 s |
| A3 Tokenomics | $0.0101 | 97 / 10 / 1 | 0.944 | $0.000312 | 2.10 s |

- **Token techniques alone (A1 vs A0):** −21.7% cost, identical quality.
- **Routing (C3, not supported):** A3 34.00 of 36 per repeat vs random routing at the same spend
  34.86 and always-Luna 34.83, while costing ~70% more than always-Luna. Its Sol calls went to
  questions Luna already answered correctly (t025 for code, t035, t018), and it did not catch
  Luna's "I don't have information" hedges (signal 0.3, below the 0.5 threshold). The "100% of
  the oracle's saving" figure compares cost only and is not evidence the router works.
- **FAQ shortcut:** 0 of 108 A3 answers (the test questions are more specific than the FAQs);
  0 safety failures.
- **Response cache (C4 fails):** reused 4 of 24 true rephrasings, all correct; 1 false hit of
  12 look-alikes: an HDMI-cable question got the saved USB-C answer. Its safety checks compare
  numbers, product names and negations, not cable or connector types.

## What the report will say

> On 36 frozen test questions, Tokenomics cut answering cost by 89.6% (95% CI 83.5–94.2%)
> against always using the frontier model. Answer quality was non-inferior within the
> pre-registered margin on the human-graded repeat (difference −0.028, 90% CI −0.056 to 0.000),
> though slightly lower than the baseline; the AI grades over all three repeats were
> inconclusive, and AI–human agreement was low (κ = 0.10). The token techniques alone saved
> 21.7% at identical quality; most of the saving comes from answering with the cheaper model.
> The router did not beat random routing on these questions, and the response cache served one
> wrong saved answer, so neither is claimed as working.
