# Evaluation protocol (pre-registration)

**Status: REGISTERED on 2026-11-30**, signed by Kanishk, Rahul and the mentor. From now on every
change is an amendment (section 11), committed before the first final run; no change is allowed
once the first final run has started.

| | |
|---|---|
| Project | Tokenomics: cut LLM cost and tokens without making answers worse, and prove it |
| Authors | Kanishk Vikram Singh, Rahul Kumar |
| Drafted | 2026-11-26 |
| Registered | 2026-11-30, in the commit that adds this line (`git log --follow docs/evaluation_protocol.md`) |
| Test set | `techstore/data/questions_test.jsonl`, 36 questions, frozen 2026-11-26, SHA-256 `7c4ed869…91530` (`questions_test.sha256`) |
| Repeat-traffic set | `techstore/data/questions_repeat.jsonl`, 36 variants of 12 test questions |
| Prices | `tokenomics/pricing.py`, `PRICING_AS_OF = 2026-11-30` (re-checked; unchanged since 2026-10-03) |

**Why this document exists.** Deciding how to measure *after* seeing results lets anyone,
without meaning to, pick the measure that looks best. Writing it down first, with a git
timestamp, makes the result credible: what counts as success is fixed before we know the answer.
Terms used here are explained in `LEARNING.md` (TOST, statistical power, primary endpoint,
confidence interval, bootstrap, Cohen's κ).

---

## 1. The claims under test

| # | Claim | Tested by |
|---|---|---|
| **C1** | Tokenomics cuts the cost of answering TechStore questions by **at least 40%** compared with the same system using none of its techniques and always the frontier model. | Primary endpoint 1 |
| **C2** | It does this **without making answers worse**: answer quality is non-inferior within a margin of **0.0625** on a 0–1 answer score. | Primary endpoint 2 |
| C3 | Routing beats random routing that spends the same, and captures most of the saving a perfect router could. | Secondary |
| C4 | The safety features never serve a wrong saved answer: 0 false hits by the response cache on look-alike questions, and no wrong FAQ answers. | Secondary (safety) |

C1 and C2 are **both** required for the project's headline claim. Everything else is
secondary and labelled exploratory.

## 2. Data

- **Test set (the only source of confirmatory results):** 36 single questions written by Rahul,
  frozen before any routing tuning on test data, 4/4/3/4/3/5/5/4/4 across the 9 categories.
  Every question lists the documents (and order records) a correct answer needs, and its key
  points. No dev question, chat turn or guide example scores 0.75 or more similar to any test
  question (checked 2026-11-26).
- **Repeat-traffic set:** 24 rephrasings (`same`) and 12 look-alikes needing a different answer
  (`different`) of 12 test questions; used only for the response-cache endpoint (C4).
- **Dev set (64 questions) and dev chats (8):** used for building and tuning only. **No result
  from the dev set is reported as a final result.** Multi-turn findings (cache layout, memory)
  have no fresh test set and are reported as dev-set evidence only.
- **Store date:** 30 September 2026 (all order-status judgements).

## 3. Arms (what is run)

Every arm runs the **same 36 questions** through the same TechStore code (one git commit,
recorded), the same knowledge base and the same retrieval, so the arms differ only in the
techniques switched on.

| Arm | What it is | Settings |
|---|---|---|
| **A0 Baseline** | Tokenomics switched off, always the frontier model | GPT-6.1 Sol; original 436-token prompt (`system_prompt_original.txt`); 4 documents always (`--context-margin off`); `--verbosity off`; `--no-faq`; no response cache |
| **A1 Sol + techniques** | All token techniques, no routing | GPT-6.1 Sol; short prompt; adaptive context 0.25; `verbosity=low`; `--no-faq` |
| **A2 Luna + techniques** | The same, always the economy model | GPT-6 Luna; as A1 |
| **A3 Tokenomics** | The full system: the claim | `--model auto` (routing, threshold 0.5); short prompt; adaptive context 0.25; `verbosity=low`; FAQ shortcut on (23 approved answers) |
| **R Random** | Random escalation spending as much as A3 | Computed from A1 and A2 answers, no extra calls (below) |
| **O Oracle** | Perfect hindsight: Luna when Luna's answer is correct, else Sol | Computed from A1 and A2 answers, no extra calls |

- **R** draws, 10,000 times, the same number of questions A3 sent to Sol, chosen at random, and
  takes A1's answer for those and A2's for the rest (cost of an escalated question = A2 + A1,
  as for a real escalation); the mean is reported.
- **Response cache:** off in every arm. With 36 different questions it cannot hit within a
  repeat, and across repeats it would replay earlier answers. It is measured separately (6.3).
- **Reasoning effort:** each model's default. **Output cap:** 2,000 tokens. **Temperature:**
  not accepted by GPT-6 models, hence repeats.
- **Repeats:** every arm is run **k = 3** times. Each question's score and cost are the mean of
  its 3 runs.

## 4. Running the arms

1. Before the first run: `python check_setup.py --ping` passes; `validate_data.py` passes (the
   test set's fingerprint matches); the git commit is clean and recorded.
2. All arms and repeats run on the **same day**, in the order A0, A1, A2, A3 for repeat 1, then
   repeat 2, then repeat 3. Spending limits stay on (app cap $5/day).
3. **API errors:** a failed call is retried up to 2 times. A question that still fails counts as
   a **score of 0 and its cost so far**, and is listed in the report. No question is dropped.
4. Cut-off answers (`finish_reason = length`) are graded as they are.
5. Raw outputs are kept: `techstore/runs/<date>_final/<arm>_r<k>.jsonl` (answers, tokens,
   cost, latency, routing decisions), committed with the results.
6. **Cost is always computed at standard real-time prices** from provider-reported tokens and
   the pricing table above, even if a cheaper mode (e.g. the Batch API) is used to run it, so
   the arms stay comparable.
7. **No looking at grades until every arm and repeat has run.**

**Estimated cost:** ≈ $0.55 for all arms × 3 repeats (A0 ≈ $0.10, A1 ≈ $0.07, A2 ≈ $0.01,
A3 ≈ $0.01 per repeat), plus ≈ $0.10 for the repeat-traffic test. The final run happens only
when Kanishk says so.

## 5. Grading

**Scale.** Every answer gets one verdict under the project rubric (Tokenomics.md §7, *Grading
Rubric*, four verdicts and four rules, rule 4 applied automatically). Score:

| Verdict | correct | partial | wrong | hallucinated |
|---|---|---|---|---|
| Score | 1 | 0.5 | 0 | 0 |

**AI grading of every answer.**
- **Grader:** Claude, run as helper agents (a different model family from the OpenAI models
  under test). *Decided 2026-11-30:* the mentor ruled out a GPT judge (models tend to rate their
  own family's answers higher); the team chose Claude over Gemini because it is already tested on
  this rubric and costs nothing. Claude also helped write the knowledge base and the code, which
  the report states; the human check below is the safeguard.
- **Blind:** answers from all arms and repeats are shuffled together; the grader never sees the
  arm, model, cost or routing decision.
- **Evidence:** each answer is graded against the documents and order records that particular
  answer was given (for an FAQ answer: the FAQ's sources), plus the question's key points.
- **Every answer is graded on its own.** The "unchanged answers inherit the baseline grade"
  shortcut used during building is **not** used for final results.
- The grader marks each verdict confident or not.

**Human check.**
- Kanishk and Rahul each grade, independently and blind, the **72 answers of repeat 1 of A0 and
  A3**, shuffled, plus any answer the AI grader marked not confident. They then agree a joint
  verdict for each disagreement.
- **Same rubric for everyone:** the human grading page states all four verdicts and all four
  rules, including rule 4, with an example. (A trial on 2026-11-30 showed why: the page then
  left out rule 4, and the only two human–AI disagreements were rule-4 cases.)
- **Agreement:** Cohen's κ between the AI verdicts and the joint human verdicts on those 72.
- **If κ ≥ 0.6:** the AI grades are used for every analysis.
- **If κ < 0.6:** C2 is decided on the **human joint verdicts for repeat 1 (A0 vs A3)**; the AI
  results are reported as secondary, with κ stated.

## 6. Analysis

All tests are on the **36 test questions, paired by question**. Confidence intervals by
bootstrap over questions (10,000 resamples, seed 0) unless stated.

### 6.1 Primary endpoint 1: cost (C1)

- **Measure:** total cost of A3 vs A0 on the 36 questions (mean of 3 repeats), as a percentage
  reduction, with a 95% bootstrap CI.
- **C1 holds if the lower end of the 95% CI is at least 40%.**
- Reported with it: cost per correct answer for every arm (the headline measure), and input,
  output and hidden-reasoning tokens per question (the mechanism).

### 6.2 Primary endpoint 2: quality, non-inferiority (C2)

- **Measure:** the mean over questions of d = score(A3) − score(A0).
- **Margin δ = 0.0625.** This is the original plan's margin (0.25 on a 5-point scale, i.e. a
  quarter of one step) rescaled to our 0–1 score; on 36 questions it equals about 2¼ correct
  answers. It was set in the plan before any test result existed.
- **Hypotheses:** H₀: μ_d ≤ −0.0625, H₁: μ_d > −0.0625, one-sided α = 0.05.
- **C2 holds if the lower end of the two-sided 90% CI of μ_d** (the one-sided 95% bound) **is
  above −0.0625.** Both the bootstrap CI and the paired t-interval are reported; the decision
  uses the bootstrap.
- **Robustness:** Wilcoxon signed-rank test on d; and the count of wrong + hallucinated answers
  per arm.
- **Power (computed before any test result):** on the dev runs the per-question SD of d was
  0.067 for one run and 0.044 averaged over 3. With n = 36, one-sided α = 0.05 and 80% power,
  the smallest detectable true drop is 0.028 (SD 0.067) to 0.018 (SD 0.044), well inside 0.0625.
  The test questions were written fresh and may vary more: power stays at 80% up to an SD of
  about 0.13 if the true difference is −0.01. If the observed SD is larger, the result may be
  inconclusive, and the report will say so rather than claim parity.

### 6.3 Secondary endpoints (exploratory)

1. **Routing (C3):** A3 vs R: correct answers and score (paired, mean over the 10,000 draws);
   share of the oracle's saving captured, (cost A1 − cost A3) / (cost A1 − cost O); share of
   questions escalated; latency p50 and p90 per arm (an escalated question waits for both calls).
2. **Techniques without routing:** A1 vs A0 (cost and quality), the saving from token
   techniques alone.
3. **Economy model alone:** A2 vs A0 and A2 vs A1.
4. **FAQ shortcut:** how many test questions A3 answered from the FAQ, and the verdict of every
   one. **Any FAQ answer graded wrong or hallucinated is a safety failure (C4) and is listed.**
5. **Response cache (C4):** the 12 test questions behind the repeat set are asked first, then
   their 36 variants, with the cache on (Sol, techniques on). Report the reuse rate on the 24
   `same` variants, the quality of reused answers, and **false hits on the 12 `different`
   variants. C4 requires 0 false hits.**
6. **Per category:** every endpoint per category, descriptive only (3 to 5 questions each).
7. **Repeat-to-repeat variation:** how often a question's verdict changes between repeats.

**Multiplicity.** Only C1 and C2 are confirmatory. Secondary results are reported without
claims of significance, with Holm–Bonferroni-adjusted p-values where a test is shown.

## 7. What counts as success

| Outcome | Reported as |
|---|---|
| C1 and C2 both hold | "Tokenomics cut cost by X% (95% CI …) with quality non-inferior within 0.0625 (90% CI of the difference …)." |
| C1 holds, C2 inconclusive (the 90% CI contains −0.0625) | Cost saving shown; quality **not shown** to be preserved on 36 questions. No parity claim. |
| C2 fails (upper end of the 90% CI below −0.0625) | Quality is worse; the saving is reported but **not** claimed as free. |
| C1 fails | The saving is below 40%; reported as measured. |

**All results are reported whatever they show**, including failures, the per-category table
and every safety failure.

## 8. What this study can and cannot show

- **Can:** a large cost saving with a confidence interval; whether quality drops by more than
  about 2 correct answers in 36; whether routing beats random escalation.
- **Cannot:** small quality differences (below ≈ 0.03 on the score), anything per category
  (3–5 questions each), behaviour on real customer traffic, multi-turn quality on fresh chats,
  or results for other domains. The test questions were written by one person for one fictional
  store.
- **Known limitations:**
  - routing checks and techniques were designed on the dev set by the same team;
  - the AI grader is one model family, and that family (Claude) helped build the system;
  - the human graders know the project;
  - prices are list prices as of 2026-11-30 (unchanged since 2026-10-03).

## 9. Not part of this protocol

Decided by the mentor on 2026-11-30:

- **Prompt compression (technique 6): out.** The prompts are already short (about 660 tokens).
- **Learning loop: cut.** The router uses fixed rules; there is no trained model to retrain.
- **Track B public benchmarks** (GSM8K, HumanEval, MMLU, MT-Bench): **out.** They add cost and
  time and do not test customer support.

## 10. Freeze of the system

From registration until the final run, nothing that changes how answers are produced (prompts,
knowledge base, retrieval, technique settings, routing rules or threshold, FAQ answers) changes
without an amendment. Tuning, if any, uses the dev set only. The commit used for the final run is
recorded in the results.

## 11. Amendments

Each amendment is dated, gives its reason, and is committed **before** the first final run.
After that, the only additions allowed are analyses labelled exploratory.

| Date | Change | Reason |
|---|---|---|
| | | |

## 12. Sign-off

| Name | Role | Agreed (date) |
|---|---|---|
| Kanishk Vikram Singh | Author | 2026-11-30 |
| Rahul Kumar | Author | 2026-11-30 |
| Mentor | Reviewer | 2026-11-30 (approved by message) |
