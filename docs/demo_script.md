# Demo script

A walkthrough for presenting Tokenomics live: what to click, what the audience will see, what
to say. It runs about **10 minutes**, plus questions. **Presenter: Kanishk**, for the whole demo.

**The story in one line:** *a support chatbot can cost over 90% less with no drop in answer
quality, and we can prove it.*

Every number below is a **measured** result on our 64 development questions (real OpenAI runs,
2026-11-25/26). Those questions were used while building, so they flatter the system. The final
numbers come from the **36 frozen test questions** (pre-registered, not run yet). Say this out
loud in the demo: it's the most convincing part of the method.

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
- **Say:** "Same question, same documents, same quality. This price gap is the biggest single
  lever in the project."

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

## Part 3 — Before vs after, in numbers (2 min)

Show this table (the measured results, from `TECHNIQUES.md` and `techstore/runs/`):

| Setup (64 questions, real runs) | Cost | vs start | Correct answers |
|---|---|---|---|
| Sol, everything off (original 436-token instructions) | $0.1721 | — | 64 / 64 |
| Sol + token techniques (short instructions, adaptive context, `verbosity=low`) | $0.1242 | **−28%** | 64 / 64 |
| + routing (Luna first, Sol only when needed; replayed from real answers) | $0.0104 | **−94%** | 63 correct, 1 partial, **0 wrong** |
| + Batch API, for work that can wait up to 24 hours | half of any row above | −50% per token | same answers |

> "The token techniques shave 28% off the expensive model. Routing changes which model
> answers, and that's where most of the saving is. Batch halves whatever is left, for work that
> isn't urgent, like our own test runs."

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
   advance.
5. **Safety tests.** Questions that look alike but need different answers ("Can I cancel
   *before* the order ships?" vs "*after*", or order 48390 vs 48391) must never share a cached
   answer. CI checks 45 such pairs on every change.
6. **Spending limits.** A runaway loop would have cost $29. The limits cap it at about $1.

## Part 5 — Close (30 s)

> "Same answers, about a tenth of the price, on our development questions. The frozen test set
> will show whether that holds on questions we never saw. And because the gateway speaks
> OpenAI's API, any app can switch to it by changing two settings."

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

**"Is the router smarter than random?"** Slightly. Sending the same number of questions to Sol
at random costs the same, but gets 1 to 2 fewer correct answers out of 64. That held in all six
replays, but it's too small a gap to be sure of. Luna was right on nearly all 64, so most of the
saving comes from the price gap, not from clever choosing. The check exists for harder traffic,
and the frozen test set will show whether it earns its place.

**"Why not just use Luna for everything?"** On the dev set, always-Luna got 62 correct and 2
partial. The router got 63 correct and 1 partial for about $0.002 more. The router is
insurance. Its value depends on how often the cheap model struggles.

**"Aren't these numbers tuned to your own questions?"** Yes, and we say so. That's exactly why
the final numbers come only from the 36 frozen questions, judged by rules written in advance.

**"What if OpenAI changes its prices?"** Every cost comes from one dated table. CI warns after 60
days and fails after 90, and a weekly job checks it even when nobody pushes. The percentages
mostly survive a price change, because both sides of every comparison use the same table.

**"Who wrote the questions?"** The development questions: us, with help from AI. The test
questions: Rahul, with Gemini only for phrasing ideas. Not GPT, the model under test, and not
Claude, which helped write the knowledge base.

**"Is any of this real customer data?"** No. TechStore and everything in it is fictional. See
`docs/third_party_licences.md`.
