# Demo script

A walkthrough for presenting Tokenomics live: what to click, what the audience will see, what
to say. It runs about **10 minutes**, plus questions. **Presenter: Kanishk**, for the whole demo.

**The story in one line:** *we cut a support chatbot's cost by about 90%, proved it on
questions we never tuned on, and found exactly where the cheap model loses a little quality.*

The headline numbers (Part 3) come from the **36 frozen test questions**, run on 1 Dec 2026
under rules registered before the run ([results](../techstore/runs/2026-12-01_final/results.md)).
Numbers quoted during the live demo (Part 2) are from the 64 development questions we built on.
Say this out loud: the method is the most convincing part, including the claims that **didn't**
pass.

---

## Before the day

| When | What | Command or check |
|---|---|---|
| A week before | Prices still current? | `python -m tokenomics.pricing` must say under 60 days. If not, re-check the prices on OpenAI's pricing page and update `tokenomics/pricing.py` |
| A week before | Everything installed and working | `cd techstore && python check_setup.py` (free) |
| A day before | Rehearse end to end **in mock mode** | `streamlit run app.py`, Mock mode **on** (no key, no spend) |
| A day before | Decide: real answers or mock? | Real mode shows real answers and timings. The whole demo costs **under $0.02** (about ten questions, mostly on Luna) |
| A day before | Langfuse (optional) | If keys are in `.env`, each answer gets a "View this trace in Langfuse" link. Log in to Langfuse in a browser tab beforehand |
| On the day | Open these tabs | (1) the app, (2) a terminal in `techstore/`, (3) this script, (4) Langfuse, (5) the GitHub repo |
| On the day | Fresh session | Click **New conversation**, so the session spend starts at $0 |

**The model must be set to `auto`** (the default) for parts 2 to 4.

---

## Part 1 — The problem (1 min)

*Nothing on screen yet, or the repo README.*

> "Companies that put a chatbot on GPT-class models pay per **token**, roughly per word, for
> what they send and what they get back. Most of that money is wasted. Long instructions get
> resent every time. Documents that don't matter get stuffed in. Answers run longer than
> needed. And the most expensive model answers questions a model 20 times cheaper could
> handle.
>
> We built **Tokenomics**: a set of techniques, plus a gateway any app can put in front of
> OpenAI, that cut that waste. **TechStore**, a pretend electronics shop's support bot, is our
> test app."

## Part 2 — The live app (4 min)

`streamlit run app.py` → the chat on the left, the **Inspector** on the right.

> "The left side is what a customer sees. The right side is the important half: what each
> answer cost and why."

Point at the bottom of the Inspector after the first question: **Techniques on: ✅ short
instructions · ✅ verbosity=low · ✅ adaptive context · ✅ FAQ shortcut · ✅ routing · …**

### 2a. A common question costs nothing

Click the preset **"Can I return opened headphones?"**

- **The audience sees:** an answer straight away. The Inspector shows **⚡ Answered by the faq
  with no model call**, cost **$0.000000**.
- **Say:** "Support traffic repeats itself: the same few questions come up again and again. We
  keep 23 answers that Rahul checked by hand. When a question means the same thing as one of
  them, we answer from that list in about 8 milliseconds, and no model is called. An answer
  nobody has approved is never served. That's how we caught 'price drop' questions landing on
  the 'price match' answer."

### 2b. A normal question goes to the cheap model first

Click **"Where is my order #48213?"**

- **The audience sees:** the Inspector shows **🔀 Routing: economy model `gpt-6-luna`** (default:
  cheap model first), the order record that was attached (**#48213**), and the documents found.
  The cost is a fraction of a cent.
- **Say:** "Every question goes to the cheap model, Luna, first. It costs one twentieth of Sol.
  After Luna answers, we check its answer for warning signs: hedging like 'I think' or 'not
  sure', an answer that's too short for the question, one that refuses and then answers
  anyway, or one that repeats itself. If enough signs appear, we ask Sol instead. On our 64
  development questions that happened one to three times. Luna was good enough almost every
  time."

### 2c. Some questions go straight to the expensive model

Type: `My order sync script fails. Traceback (most recent call last): HTTPError 401. Why?`

- **The audience sees:** **🔀 Routing: frontier model `gpt-6.1-sol` (code in the question)**.
  The cost is about **20× higher** than 2b.
- **Say:** "Some questions aren't worth gambling on: anything with code, very long questions, or
  requests that need tools or strict JSON. Those skip the cheap model."

### 2d. The same question on both models (the 20× gap)

Change **Model** to `gpt-6.1-sol` and ask 2b's question again. Then switch back to `auto`.

- **The audience sees:** the same kind of answer, at a much higher **Cost**.
- **Say:** "Same question, same documents, a similar answer. This price gap is the biggest
  single lever in the project, and on our test questions the cheap model's answers were only
  slightly worse."

### 2e. An off-topic question is declined (optional)

Type: `What's the capital of France?`

- **Real mode:** the bot declines with the fixed refusal line. The Inspector shows "**not
  escalated: a plain decline or refusal (frontier would decline too)**".
- **Say:** "It stays on topic even when it knows the answer. A refusal is the right answer here,
  so we don't pay Sol to refuse a second time."
- **Mock mode:** skip this step. The stand-in model doesn't really refuse.

### 2f. A follow-up question (optional, real mode)

Ask a follow-up to an earlier answer, such as `and how long does the refund take?`

- **Real mode:** the Inspector shows the turn number. In longer chats it also shows "**N prompt
  tokens served from provider cache**".
- **Say:** "In a conversation the earlier turns are resent every time. We order the prompt so
  OpenAI can reuse it from its cache at a much lower price. On long chats that cut the bill
  26.5%, measured."

## Part 3 — Before vs after, on the test questions (2.5 min)

Show this table: the final, pre-registered run on Rahul's 36 frozen test questions, three
repeats per setup (`techstore/runs/2026-12-01_final/results.md`):

| Setup (36 test questions, 3 repeats) | Cost per run | vs baseline | Correct / partial / wrong (of 108) |
|---|---|---|---|
| A0: Sol, everything off | $0.0974 | — | 105 / 3 / 0 |
| A1: Sol + token techniques | $0.0763 | **−21.7%** | 105 / 3 / 0 |
| A2: Luna + token techniques | $0.0059 | −93.9% | 101 / 7 / 0 |
| A3: **Tokenomics** (+ FAQ, routing) | $0.0101 | **−89.6%** | 97 / 10 / 1 |

> "The token techniques saved 21.7% with exactly the same quality. Switching most questions to
> the cheaper model takes the saving to about 90%. That's where the quality cost is too: a few
> more partial answers, mostly the cheap model saying 'I don't have information' when the
> documents did have it."

Then the four claims, in one slide:

| Claim (registered before the run) | Result |
|---|---|
| C1: at least 40% cheaper | ✅ −89.6% (95% CI 83.5–94.2%) |
| C2: quality no worse than a 0.0625 margin | ✅ −0.028 on the human-graded repeat (90% CI −0.056 to 0.000) |
| C3: routing beats random routing | ❌ Not on these questions |
| C4: the cache never serves a wrong answer | ❌ One false hit |

> "Two claims passed, two didn't, and we report all four. C2 passed narrowly, and on the AI's
> grades over all three repeats it was inconclusive, so we say 'slightly worse, within the
> margin', not 'the same'. Our own safety test caught the cache serving a USB-C answer to an
> HDMI question. Finding that is what the test is for."

**Optional live proof in the terminal** (mock mode, free). The same question, everything off,
then everything on:

```bash
cd techstore
python cli.py --mock --model gpt-6.1-sol --system-prompt system_prompt_original.txt \
  --verbosity off --context-margin off --no-faq "Can I return a laptop I bought 10 days ago if I've opened it?"
python cli.py --mock --model auto "Can I return a laptop I bought 10 days ago if I've opened it?"
```

Look at the `--` summary line of each: about **821 prompt tokens, $0.0026** for the first, and
**668 tokens, $0.0001** for the second, about 23× cheaper. (In mock mode the answer length is
assumed, so only the prompt side of the saving shows.)

**Optional, Batch** (mock, free, about 30 s):

```bash
mkdir -p /tmp/demo && python batch_run.py start --mock --model gpt-6.1-sol --batch data/questions_dev.jsonl --out /tmp/demo/sol.jsonl
```

It ends with: `cost $0.0692 at batch prices ($0.1385 at standard prices)`. It needs a new
`--out` path each time.

## Part 4 — Why you can trust the numbers (2 min)

This part turns a cost demo into an experiment. Show the files as you speak.

1. **Quality is graded, not assumed.** Every answer is marked correct, partial or wrong against
   the knowledge base (`quality_check.py`). A cheaper setup only counts if quality holds.
2. **A frozen test set.** Rahul wrote 36 new questions that the system was never tuned on. A
   fingerprint (SHA-256) locks them: editing one fails our checks
   (`data/questions_test.sha256`).
3. **Rules written before the results.** The pass/fail rules (at least 40% cheaper,
   quality no worse than a set margin) were signed off and committed in `docs/evaluation_protocol.md` on
   30 Nov 2026, before the final run. Git's timestamp proves the order.
4. **Fair comparisons for routing.** We also compare it with a *random* router that sends the
   same number of questions to Sol, and with an *oracle* that knows the right answer in
   advance. On the test questions our router **did not beat random**, and we report that.
5. **Graded blind, and checked by a person.** Claude graded all 432 answers without knowing
   which setup wrote them; Rahul re-graded 133 blind. Their agreement was low (κ = 0.10), so by
   our own rule his grades decided the quality claim.
6. **Safety tests.** Questions that look alike but need different answers ("Can I cancel
   *before* the order ships?" vs "*after*", or order 48390 vs 48391) must never share a cached
   answer. CI checks 45 such pairs on every change.
7. **Spending limits.** A runaway loop would have cost $29. The limits cap it at about $1.

## Part 5 — Close (30 s)

> "About a tenth of the price, on questions we never tuned on, with answers only slightly worse
> and within the margin we set in advance. We also found what to fix next: the cheap model's
> over-caution, the router's signals, and one gap in the cache's safety checks. And because the
> gateway speaks OpenAI's API, any app can switch to it by changing two settings."

---

## If something breaks

| Problem | Do this |
|---|---|
| No internet or the API fails | Turn **Mock mode** on. Routing, FAQ, retrieval and cost accounting still work; only the answer text is a placeholder |
| The app won't start | Show the CLI commands from Part 3, or the recorded video |
| A real answer is wrong or odd | Say so. That's what grading and the test set are for. Open the trace to show what the model was given |
| Langfuse is down | Skip the trace link. The Inspector shows the same numbers |
| The price warning shows in the sidebar | Means the price table is over 60 days old. Explain that it's an automatic reminder to re-check prices |

Keep a **screen recording** of a good rehearsal as a last-resort backup.

## Questions to expect (honest answers)

**"Quality dropped. Is Tokenomics worth it?"** On the test questions: 97 of 108 correct, 10
partial, 1 wrong, against 105 / 3 / 0 for the baseline, at 89.6% less cost. The losses are mostly
partial answers, not wrong ones. Whether that trade is right is a business choice; we measured it
so it can be made with data.

**"Why does C2 pass on one grader but not the other?"** The registered rule: if the AI grader and
the human agree too little (κ < 0.6), the human grades on repeat 1 decide. κ was 0.10, so Rahul's
grades decided, and C2 holds (−0.028, inside −0.0625). On those same 72 answers the AI's grades give
exactly the same result; the AI's inconclusive result comes from repeats 2 and 3, which the rule
doesn't use. We report both.

**"Why is κ so low if they agreed on 86%?"** Almost every answer is "correct" for both, so 85%
agreement is expected by chance; κ removes that. Where they differed, it was two readings of the
rubric: Rahul judged against the whole knowledge base, the AI against only what the model was
given. A calibration round before grading would have aligned them.

**"Is the router smarter than random?"** Not on our test questions: 34.0 of 36 against 34.9 for a
random router with the same spend. It sent questions to Sol that Luna already answered correctly,
and missed Luna's "I don't have information" answers. On the development set it looked slightly
better than random; the test set didn't confirm that, which is exactly why we keep a test set.

**"Why not just use Luna for everything?"** On these questions, always-Luna was the best value:
$0.0059 per 36 questions and 34.8 of 36. The router is insurance for harder traffic than this test
set contained, and its signals need work.

**"Would you ship the response cache?"** Not as it is. Our safety test found one false hit (HDMI
vs USB-C cable). It's off by default in TechStore; a guard for product and connector terms is
the fix, tested on new pairs.

**"Why not fix those and re-run?"** Changing the system after seeing the test results would make
the test meaningless. Fixes get tested on new questions.

**"Aren't 36 questions too few?"** Yes, and we say so. It's enough to prove the cost saving
clearly, not enough to rule out every small quality difference. More questions is the top next
step.

**"What if OpenAI changes its prices?"** Every cost comes from one dated table. CI warns after 60
days and fails after 90, and a weekly job checks it even when nobody pushes. The percentages
mostly survive a price change, because both sides of every comparison use the same table.

**"Who wrote the questions?"** The development questions: us, with help from AI. The test
questions: Rahul, with Gemini only for phrasing ideas. Not GPT, the model under test, and not
Claude, which helped write the knowledge base and graded the answers.

**"Who graded, and was it blind?"** Claude graded all 432 answers without seeing the setup,
model or cost. Rahul graded 133 of them blind. Kanishk stepped out of grading after seeing the
AI's grades, and that is recorded as a deviation.

**"Is any of this real customer data?"** No. TechStore and everything in it is fictional. See
`docs/third_party_licences.md`.
