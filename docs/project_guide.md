  # Tokenomics: the complete project guide

Everything in one place, for preparing the presentation and viva: how the system works, every
technique explained with an everyday comparison, the tech stack and the technical questions
examiners ask, and **every folder and file**: what it is, what it does, and what breaks if it
is missing.

Terms are explained as they come up; the full glossary is [LEARNING.md](../LEARNING.md).
Numbers in the technique sections are from the **64 development questions** we built on. The
final claims come from the **36 frozen test questions** (1 Dec 2026): **−89.6% cost** (C1 holds),
quality within the pre-registered margin on the human-graded repeat (C2 holds, narrowly), routing
no better than random (C3 not supported), one response-cache false hit (C4 fails). Full results:
[techstore/runs/2026-12-01_final/results.md](../techstore/runs/2026-12-01_final/results.md).

---

## Contents

1. [The project in one minute](#1-the-project-in-one-minute)
2. [What happens to one question, step by step](#2-what-happens-to-one-question-step-by-step)
3. [The techniques, explained properly](#3-the-techniques-explained-properly)
4. [Tech stack](#4-tech-stack)
5. [Technical questions you may be asked](#5-technical-questions-you-may-be-asked)
6. [Where the documents and questions are](#6-where-the-documents-and-questions-are)
7. [Every folder and file, explained](#7-every-folder-and-file-explained)
8. [Files that exist only on your computer](#8-files-that-exist-only-on-your-computer)
9. [What depends on what (if X is missing)](#9-what-depends-on-what-if-x-is-missing)

---

## 1. The project in one minute

**The problem.** Companies that put an AI chatbot on their website pay the AI provider (here
OpenAI) for every **token**: a piece of a word, about ¾ of a word. They pay for the tokens they
**send** (input: the instructions, the documents, the question) and, at 5× the price, for the
tokens the model **writes** (output). Most of that money is wasted: the same long instructions
are re-sent every time, documents that don't matter are stuffed in, answers ramble, and the most
expensive model answers questions a model 20× cheaper could handle.

**What we built.**
- **Tokenomics** (`tokenomics/`): a set of cost-cutting techniques, plus a **gateway**, a small
  server that sits between any app and OpenAI and applies them. An app switches to it by
  changing two settings.
- **TechStore** (`techstore/`): a pretend Indian electronics shop's customer-support chatbot,
  our test app. Everything is measured on it.
- **The proof**: every saving is checked for answer quality. The final claims come from 36
  questions nobody tuned on, with pass/fail rules written down before the run.

**The two models.**

| | GPT-6.1 Sol ("frontier": strong, expensive) | GPT-6 Luna ("economy": cheaper) |
|---|---|---|
| Input, per 1M tokens | $2.00 | $0.10 |
| Output, per 1M tokens | $10.00 | $0.50 |

Sol costs **20× Luna per token**. Per answer the gap is smaller (about 12–15×) because Luna
"thinks" more before answering, and hidden thinking is billed as output.

---

## 2. What happens to one question, step by step

This is the single most useful picture for the presentation. Everything else hangs off it.

```
Customer: "Where is my order #48213?"
     │
     ▼
① Spending limits ──── over budget? → polite refusal, $0
     │
     ▼
② FAQ shortcut ─────── clearly one of 23 approved common questions? → saved answer, $0, ~8 ms
     │
     ▼
③ Response cache ───── (off by default) asked before with the same meaning? → saved answer, $0
     │
     ▼
④ Retrieval ────────── find the best documents in the knowledge base (meaning search)
     │                  + attach order #48213's record + any product the question names
     ▼
⑤ Adaptive context ─── keep only documents close to the best match (1–4 of them)
     │
     ▼
⑥ Build the prompt ─── short instructions + documents + order record + today's date + question
     │                  + verbosity=low (ask for a short answer)
     ▼
⑦ Routing: choose ──── code or a very long question? → Sol.  Otherwise → Luna first.
     │
     ▼
⑧ Call the model ───── OpenAI returns the answer and the exact token counts
     │
     ▼
⑨ Routing: check ───── does Luna's answer look weak? (hedging, too short, refusal-then-answer…)
     │                  yes → ask Sol once and use its answer (pay for both)
     ▼
⑩ Record ───────────── true cost from the price table, latency, tokens → results file + Langfuse
     │
     ▼
Answer shown to the customer; the Inspector panel shows what happened and what it cost
```

Where it lives: steps ①–⑩ are run by `techstore/agent.py` (`SupportAgent.ask`), using the
technique code in `tokenomics/`. Through the gateway, ①, ③ and the memory step run in
`tokenomics/gateway.py` instead, for any app.

---

## 3. The techniques, explained properly

Each technique attacks **one part of the bill**. They stack, and the savings **multiply**
rather than add: a 16% cut followed by a 10% cut is 1 − 0.84 × 0.90 ≈ 24%, because the second
cut applies to what is left.

Our yardstick is **cost per correct answer** = total cost ÷ answers graded correct. A trick
that saves money but breaks answers makes this number *worse*, so it can't fool us.

The "before" picture (Sol, Oct 2026): one question ≈ **877 input tokens** (436 instructions,
381 documents, 26 order data, ~25 question and date) + **94 output tokens** ≈ **$0.0027**.

---

### Technique 1. Shorter instructions ✅ on by default

**Everyday comparison:** a shop manager who reads new staff the same two-page rule sheet before
*every* customer. Rewrite it as one page with the same rules and every customer gets served
faster.

**The problem:** the system prompt (the fixed rules the bot follows) was 436 tokens, 50% of
every prompt, re-sent with every single question.

**What we did:** rewrote it with **every rule kept**, including the exact refusal sentences,
in fewer words:

> Before: "For billing disputes, list every charge you can see and explain the resolution step
> by step, including amounts."
> After: "Billing disputes: list every charge with its amount, then the resolution step by step."

**Result:** 436 → **283 tokens**. Tokens per question −16%, **cost per correct answer −15%**,
and quality *rose* slightly (64/64 correct vs 63 + 1 wrong before).

**Files:** `techstore/system_prompt.txt` (in use), `techstore/system_prompt_original.txt`
(the old one, kept for the baseline).

**Say:** "Anything sent on every request is the first place to cut. Same rules, a third fewer
words."

---

### Technique 2. Reasoning-effort control ⚪ measured; not on by default

**Everyday comparison:** a student who writes pages of rough work for "2 + 2". The rough work
isn't handed in, but you still pay for the paper.

**The problem:** newer models **think privately** before answering. Those hidden tokens are
billed as output (the 5× price) although nobody sees them. We found Luna thinks about **84
hidden tokens per question**; Sol about 6.

**What we did:** OpenAI's `reasoning_effort` setting (`none / low / medium / high` on Luna).

**Result:** with `none`, Luna's output fell 155 → 55 tokens and cost per correct answer fell
**35%**. But quality dipped: one answer invented a refund date, another missed warranty facts.

**Status:** a real lever, but only safe for simple questions, so it is **not switched on by
default**. Setting: `REASONING_EFFORT` in `config.py`; code: `tokenomics/techniques.py`
(`apply_reasoning`).

**Say:** "We found hidden costs you can't see in the answer, measured them, and decided the
quality risk wasn't worth it by default."

---

### Technique 3. Answer-length control ✅ on by default (`verbosity=low`)

**Everyday comparison:** a support agent who answers "Yes, 30 days" instead of "Hello! Thank
you so much for reaching out! … Let me know if there's anything else!"

**The problem:** the visible answer is output, the most expensive kind of token. Sol's answers
had greetings and closing offers.

**Two ways we tried:**
1. A "be brief" rule added to the instructions. It shortened answers 15%, **but** it added 55
   input tokens to every prompt, which ate the whole saving (−0.5% cost). Dropped.
2. OpenAI's `verbosity` setting (low / medium / high). Shortens answers just as much and costs
   **no extra input**. Kept.

**The break-even maths (a good viva point):** the rule costs 55 input tokens × $2/1M =
$0.00011 per call; each output token saved is worth $10/1M = $0.00001, so answers must shrink
by at least 11 tokens just to break even.

**Result:** `verbosity=low`: **Sol −5.5% cost, 64/64 correct**.

**Files:** `config.py` (`VERBOSITY`), `tokenomics/techniques.py` (`apply_length`); the gateway
adds it to GPT-6 requests that don't set it.

---

### Technique 4. Sentence-level trimming ❌ rejected, with evidence

**Everyday comparison:** tearing out "irrelevant" paragraphs from a manual before handing it
over, and accidentally tearing out the price list.

**The idea:** send only the sentences inside each document that match the question.

**Why rejected:** we checked it **for free** before spending anything: of the 207 numbers Sol
quoted in correct answers, how many survive trimming? Even the gentlest setting lost **11%**,
for example the Y500 headphones' price, and express delivery's ₹149. Our documents are short
(94 tokens on average), so the "less related" sentence often holds the key fact. And the
possible saving was small (−13% of document tokens).

**Status:** code kept but off (`PASSAGE_MARGIN` / `--passage-margin`).

**Say:** "Rejecting a technique with evidence, before spending money, is a result too."

---

### Technique 5. Adaptive context ✅ on by default

**Everyday comparison:** a librarian who usually hands you the 4 closest books, but when one
book is obviously *the* answer, hands you just that one.

**The problem:** we always sent the 4 best-matching documents, 44% of the prompt. Often one is
a clear winner and the rest are noise.

**How it works:** retrieval gives each document a similarity score (0 to 1). Keep only
documents scoring within **0.25** of the best one (at least 1, at most 4). Whole documents
only, never cut inside one. Named products and order records are always kept.

```
"Can I return earbuds I already opened?"
  Non-Returnable Items      0.71   ← kept (the best)
  Earbuds troubleshooting   0.42   ← dropped (0.29 below the best)
  Studio Buds product page  0.39   ← dropped
```

**Result:** 4.03 → 3.41 documents per question on average; **no needed document dropped**;
**Sol −12.4% cost, 64/64 correct**. With technique 3 on top: Sol −16%.

**Files:** `config.py` (`CONTEXT_MARGIN = 0.25`), `techstore/agent.py` (`build_context`).

---

### Technique 6. Prompt compression ❌ out (mentor's decision, 30 Nov 2026)

**The idea:** a small model squeezes words out of documents ("TechStore accepts returns within
30 days of delivery" → "Returns within 30 days of delivery"). Tool: Microsoft's LLMLingua.

**Why out:** our prompts are already short (~660 tokens), so there is little left to squeeze,
and technique 4 showed our documents are fragile: compression could drop a "not" or a number.

---

### Technique 7. Safe response cache ✅ built; off by default in TechStore

**Everyday comparison:** a help-desk worker who keeps a notebook of answers already given. If
someone asks the same thing again, they read it out instead of researching it again. But they
must be careful: "Can I cancel *before* shipping?" and "*after* shipping?" look alike and need
different answers.

**How it works, two levels:**
1. **Exact:** the same question again (ignoring capitals, spaces and end punctuation).
2. **Same meaning:** questions turned into "meaning as numbers" (embeddings); if similarity is
   ≥ **0.88**, it's a candidate, but only reused if **every safety check** passes:

| Check | What it stops |
|---|---|
| Same namespace: same instructions, knowledge version, model and settings | An old answer surviving a policy change |
| Same numbers, amounts, dates, emails and product names | Order 48213's answer going to order 48217; ₹500 vs ₹1,500 |
| No negation or opposite flip | "turn **on**" answered with "turn **off**"; with/without |
| Similar length; short enough to read whole | A short question matching a long, different one |
| Never personal or time-sensitive | "my order", order numbers, "today", "in stock" |

**Why 0.88:** in our safety suite the most similar *dangerous* pair scores 0.79 and the least
similar *true* rephrasing 0.86, so 0.88 sits above every dangerous pair.

**Result (development):** blocked 45/45 dangerous look-alike pairs; reused 27/30 true
rephrasings. CI re-runs this suite with the real model on every push. The saving equals how
often customers repeat themselves.

**Why off by default in TechStore:** experiments must call the model every time, or a repeated
run would just replay saved answers. It is on in the gateway.

**Files:** `tokenomics/response_cache.py`, `techstore/cache_safety.py`,
`techstore/data/cache_pairs.jsonl`.

---

### Technique 8. FAQ shortcut ✅ on by default

**Everyday comparison:** a printed card at the counter answering the 23 questions everyone
asks. No staff time needed, and every card was checked by the manager before printing.

**Difference from the cache:** a cache helps only from the *second* time a question is asked.
The FAQ shortcut helps from the **first** time, because the answers are written in advance.

**How it works:** 23 answers written from the documents, **each approved by a person (Rahul)**.
A saved answer reaches the customer with no model checking it, so unapproved answers are never
served. A question qualifies only if:
1. its meaning is close to one FAQ (similarity ≥ **0.75**);
2. it's clearly closer to that FAQ than to any other (no near-tie);
3. it contains no digits (order numbers or amounts need a personal answer);
4. it's a single question;
5. it doesn't name a specific product.

**Result (development):** answered 3 of 64 questions, in **~8 ms instead of ~3 s**, **$0**,
0 wrong matches. Our questions were deliberately hard; real traffic has more common questions.

**Files:** `tokenomics/faq.py` (matcher), `techstore/data/faq.jsonl` (the 23 answers),
`techstore/faq_shortcut.py` (evaluate and approve), `techstore/FAQ_REVIEW.md` (the review).

---

### Technique 9. Conversation memory ✅ built; off by default

**Everyday comparison:** in a long phone call you don't repeat the whole call before each new
sentence; you remember the last bit and the key facts.

**The problem:** with OpenAI's format, every new message is sent **with the whole chat so far**,
so each turn costs more than the one before (~100 tokens more per turn).

**How it works:** keep the last 2 exchanges word for word and shrink older ones in one of three
ways:
- **window:** drop them (free; forgets early details);
- **facts:** replace them with a note of the earlier questions plus every order number, amount
  and date (free);
- **summary:** a short Luna-written summary, *rolling* (each old turn summarised only once).

**Result:** simulated −24% over 10 turns, −46% over 20; no context lost in real chats.

**Why off:** it clashes with technique 10. Trimming rewrites the *beginning* of the prompt, and
prompt caching only works if the beginning stays identical. **Techniques interact**, which is
a good viva point.

**Files:** `tokenomics/techniques.py` (`apply_memory`, `facts_note`), `MEMORY_MODE` in
`config.py`.

---

### Technique 10. Provider prompt caching ✅ default for chats

**Everyday comparison:** a printer that charges full price for a new page but a tiny fee to
reprint a page it printed a few minutes ago.

**OpenAI's rule:** if a prompt (1,024+ tokens) **starts exactly like** one sent in the last ~30
minutes, the repeated part is billed at **0.05×** on Sol. But writing a new prompt into that
cache costs **1.25×**, so it only pays if it gets reused.

**The hidden trap we found:** our "classic" layout put each turn's documents near the top, so
the beginning changed every turn. Long chats were paying the 1.25× write fee and never getting
reuse: **up to +22% for nothing**.

**The fix, a "cache layout":** fixed instructions first, then the conversation exactly as sent,
then this turn's documents last. Each turn's prompt now starts exactly like the previous one.

**Result (real, 2 long chats of 13 turns):** **−26.5% cost**, and 26/26 turns right vs 23/26.
The old layout made the bot take back its own correct earlier answers.

**Note:** it doesn't apply to single questions: they're under 1,024 tokens.

**Files:** `CHAT_LAYOUT` / `PROMPT_LAYOUT` in `config.py`, `techstore/prompt_cache_sim.py`
(simulator), billing in `tokenomics/pricing.py`.

**Say:** "The cheapest setup sends the *most* tokens (3× more), which is why we measure cost,
not tokens."

---

### Technique 11. Batch API and Flex ✅ built, confirmed live

**Everyday comparison:** posting a parcel by standard delivery instead of express: same
parcel, half the price, it just arrives later.

**How it works:** OpenAI charges **exactly half** for work that can wait:
- **Batch API:** send a whole file of requests; answers come within 24 hours.
- **Flex:** a normal request marked `service_tier="flex"`; slower, sometimes refused at busy
  times (refusals aren't charged).

Good for test runs, benchmarks and overnight jobs; useless for a live chat.

**Result (live, 30 Nov):** 64 questions on Luna: $0.0085 → **$0.0043**, finished in about 45
minutes, 0 failures.

**Files:** `tokenomics/batch.py`, `techstore/batch_run.py`.

---

### Technique 12. Spending limits ✅ on by default

**Everyday comparison:** a prepaid mobile plan: the balance is checked *before* the call, not
after the bill arrives.

**How it works:** before every model call, estimate its cost and decide:

| Situation | Action |
|---|---|
| Whole app over its daily cap ($5) | Refuse everything (runaway-loop guard) |
| A user past 80% of their daily budget | Switch them to Luna (still answered, much cheaper) |
| A user at 100% of their budget | Polite refusal, no model call, $0 |
| More than 20 messages a minute from one user | "Please wait a moment" |

After the call the **actual** cost is recorded, so estimates never drift from the bill.

**Result (mock):** a looping bug that would have cost about $29 overnight was stopped at $1.

**Files:** `tokenomics/spending_limits.py`; settings in `config.py`; ledger in
`techstore/.cache/spend.sqlite`.

---

### Technique 14. Model routing ✅ on by default: the biggest lever

(Number 13 was the gateway itself in the roadmap, and the "learning loop" was cut by the
mentor.)

**Everyday comparison:** a hospital triage nurse. Most patients see the junior doctor (fast,
cheap). Some go straight to the specialist. And if the junior looks unsure, the nurse sends
the patient on to the specialist.

**How it works, two steps:**

1. **Choose (before calling):** Luna, unless a hard rule says Sol:
   - code in the question (```, "Traceback", "def …(", …);
   - a very long question (over 250 tokens);
   - the request needs tools or a strict JSON format;
   - this chat escalated in its last 3 turns ("sticky").
2. **Check (after Luna answers):** score warning signs, each with a strength:

| Warning sign | Strength |
|---|---|
| A refusal line, then an answer anyway | 0.8 |
| Too short for a "compare / explain" question | 0.6 |
| Unfinished text | 0.4 |
| Hedging ("I'm not sure", "I think") | 0.35 each |
| "I don't have information about…" | 0.3 |

   They combine as independent evidence: **U = 1 − (1 − s₁)(1 − s₂)…**, so one strong sign or
   two weak ones can trigger. If **U ≥ 0.5**, the same request goes **once** to Sol, and we pay
   for both.

   **No escalation** when: the answer was cut off by the length limit (Sol would be cut off
   too); it's a plain refusal (Sol would refuse too); or the spending limit would be crossed.

**Why cheap-first makes sense:** an escalated question costs Luna + Sol, but with a 20× price
gap, cheap-first is still cheaper than always-Sol unless about 95% of questions escalate.

**Fair tests built in:** we compare the router with a **random router** (sends the same number
of questions to Sol, chosen at random) and an **oracle** (knows in hindsight which questions
Luna got wrong). A good router must beat random.

**Files:** `tokenomics/routing.py`, `techstore/routing_replay.py`; on with `model="auto"`
(TechStore's default).

---

### Supporting technique: retrieval (the foundation, not a cost technique)

**Everyday comparison:** an open-book exam where you're allowed to bring only the 4 most
relevant pages, not the whole textbook.

**Why it exists:** sending all 86 documents with every question would cost ~7,700 input tokens
instead of ~500, about **7× the cost** (measured with the real tokenizer), and growing with every document. Retrieval (finding only
the relevant documents) is what makes the bot affordable at all. This pattern is called
**RAG**, retrieval-augmented generation.

**How:** each document and the question are turned into **embeddings** (384 numbers that
capture meaning) by the small, free **all-MiniLM-L6-v2** model, running on our own computer.
Documents whose numbers point in the most similar direction (**cosine similarity**) win. A
**keyword** search (BM25) is the backup when the embedding library isn't installed.

**Why embeddings:** on 14 new questions, embedding search found the right document 14/14;
keyword search 8/14.

---

### The gateway (how techniques reach any app)

**Everyday comparison:** a smart plug between your appliance and the wall socket: the
appliance doesn't change, but the plug now controls and measures the electricity.

An app changes two settings and nothing else:

```
OPENAI_BASE_URL=http://localhost:8000/v1      (our gateway instead of OpenAI)
OPENAI_API_KEY=tk-...                          (a Tokenomics key, not the OpenAI key)
```

Each request then goes: **key check → response cache → memory trimming → spending limits →
OpenAI → true cost recorded**. The app never sees the real OpenAI key; we only store a SHA-256
fingerprint of each Tokenomics key. `"model": "auto"` turns on routing.

**Files:** `tokenomics/gateway.py`, `tokenomics/keys.py`, `tokenomics/README.md`.

---

### What was on in the final setup (A3, "Tokenomics")

| On | Off, or not used in the final run |
|---|---|
| Shorter instructions (1), `verbosity=low` (3), adaptive context (5), FAQ shortcut (8), spending limits (12), routing (14) | Reasoning control (2), response cache (7, tested separately), memory (9), prompt caching (10: single questions are too short), Batch/Flex (11: we needed live response times), trimming (4) and compression (6) |

The four setups in the final run, so you can explain the design:

| Setup | Model | Techniques | What it isolates |
|---|---|---|---|
| A0 baseline | Sol | none (original prompt, no context margin, no verbosity, no FAQ) | "before" |
| A1 | Sol | token techniques, no FAQ | what the token techniques alone do |
| A2 | Luna | token techniques, no FAQ | what the cheap model alone does |
| A3 Tokenomics | auto (routing) | everything adopted | the full system |

Changing one thing at a time between setups is what lets us say *which* change caused what.

---

## 4. Tech stack

### The short version, for a slide

**Python** · **OpenAI API** (GPT-6.1 Sol, GPT-6 Luna) · **sentence-transformers / MiniLM**
(embeddings) · **NumPy** · **Streamlit** (demo app) · **FastAPI + Uvicorn** (gateway) ·
**SQLite** (cache, spend ledger) · **Langfuse** (tracing) · **pytest + ruff** (tests and lint)
· **GitHub Actions** (CI) · **Docker** · **JSONL** data files.

### The full table, with the "why"

| Layer | Tool | What it does here | Why this choice |
|---|---|---|---|
| Language | **Python 3.10+** (CI tests 3.10 and 3.13) | Everything | The standard for AI work; every library we need is in Python |
| LLM provider | **OpenAI API**, Chat Completions | Generates answers | The models under test; the gateway speaks its format so any OpenAI app can plug in |
| Client library | **openai** (Python SDK) | Sends requests, reads token counts | Official, also works with other OpenAI-compatible servers |
| Models | **GPT-6.1 Sol** (frontier), **GPT-6 Luna** (economy) | The expensive and the cheap answerer | A 20× price gap is what routing exploits |
| Embeddings | **sentence-transformers**, model **all-MiniLM-L6-v2** | Meaning search: retrieval, FAQ matching, response cache, answer comparison | Free, runs locally on a CPU, fast (~10 ms), 384 numbers per text, Apache-2.0 licence |
| Maths | **NumPy** | Cosine similarity between embeddings | Fast vector maths; 86 documents fit in memory, so no vector database is needed |
| ML runtime | **PyTorch** (CPU-only build) | Runs MiniLM | Required by sentence-transformers; the CPU build avoids ~2 GB of GPU code |
| Keyword search | **BM25-lite**, our own code (standard library only) | Backup retriever | Works with nothing installed, so tests run anywhere |
| Token counting | **tiktoken** (optional) | Exact token counts in mock mode and estimates | OpenAI's own tokenizer; falls back to an estimate if absent |
| Demo UI | **Streamlit** | The chat page and the Inspector panel | A web app in pure Python, no HTML/JavaScript needed |
| Gateway server | **FastAPI** + **Uvicorn** | The OpenAI-compatible HTTP server | Modern, fast, easy to test in-process; Uvicorn runs it |
| HTTP | **httpx** | HTTP client; FastAPI's test client | Used by the openai library and the tests |
| Storage | **SQLite** (built into Python) | Response cache, spending ledger | One file, no server to run, safe across threads |
| Data format | **JSONL** (one JSON object per line) | Knowledge base, orders, questions, results | Easy to read, append and diff in Git |
| Config | **python-dotenv** + `.env` file | Loads the API key and settings | Keeps secrets out of the code and out of Git |
| Observability | **Langfuse** (cloud, EU) | One trace per question: retrieval step, LLM step, tokens, cost | Built for LLM apps; we send our own cost numbers so they match our price table |
| Tests | **pytest** | ~60 TechStore tests + gateway tests, none call the API | Standard Python testing; a fake model keeps tests free |
| Lint | **ruff** | Catches unused imports, undefined names, style | Very fast; runs in CI |
| CI | **GitHub Actions** | On every push: lint, tests, data check, price-age check, cache safety suite, Docker build | Catches breakage before it reaches `main` |
| Packaging | **Docker** + **Docker Compose** | One image runs the demo or the gateway | Runs the same on any computer; MiniLM is baked in, so it starts offline |
| Integrity | **SHA-256** fingerprints | Locks the test questions; stores gateway keys safely | Any change to the file changes the fingerprint |
| Grading | **Claude** (as AI grader) + a hosted grading page (claude.ai Artifact) | Blind grading of answers; human check by Rahul | Different model family from the one under test; the mentor ruled out a GPT judge |
| Statistics | Our own Python (bootstrap, t-interval, Wilcoxon, Cohen's κ) | The pre-registered analysis | Standard methods, explained in `docs/evaluation_protocol.md` |

### Things we deliberately did *not* use (and why, if asked)

- **No LangChain or LlamaIndex:** the pipeline is ~800 lines we wrote ourselves, so every
  token is visible and measurable. A framework would hide exactly what we're measuring.
- **No vector database** (Pinecone, Chroma): 86 documents fit in memory; NumPy is enough.
  The cache's storage is behind simple methods, so Redis or Chroma could replace SQLite later.
- **No Prometheus / Grafana / streaming / circuit breakers:** cut on 13 Nov 2026 to focus on
  cost techniques; Langfuse covers observability.
- **No fine-tuning:** we cut cost by changing *what we send* and *which model answers*, not by
  training models.

---

## 5. Technical questions you may be asked

**Architecture and design**

- **"Walk me through what happens when a customer asks a question."** Use the 10-step
  pipeline in section 2.
- **"What is RAG and why do you need it?"** Retrieval-augmented generation: find relevant
  documents first, then give only those to the model with the question. Without it we'd send
  all 86 documents (~7,700 input tokens instead of ~500, about 7× the cost) or the model would answer from memory and make things up.
- **"How does the semantic search work?"** MiniLM turns text into 384 numbers capturing
  meaning; similar meanings point in similar directions; cosine similarity measures that (1 =
  same direction). We embed all documents once at start-up and compare each question to them.
- **"Why is the gateway OpenAI-compatible?"** So any existing app can adopt it by changing
  the base URL and key, with zero code changes.
- **"How do you stop the bot from making things up?"** The prompt says to use only the given
  documents; there are fixed refusal sentences for unknown or off-topic questions; an explicit
  "no matching documents" note is sent when nothing matches; and every answer is graded,
  with "hallucinated" as its own verdict.
- **"How do you handle the date?"** The store's "today" is fixed at 30 Sep 2026
  (`SIMULATED_TODAY`), because the order records are frozen. Otherwise every delivery would
  look overdue as real time passes.

**Cost and tokens**

- **"How do you calculate cost?"** OpenAI reports exact token counts per call (input, cached
  input, output including hidden reasoning). We multiply by our dated price table in
  `tokenomics/pricing.py`. Langfuse shows the same numbers, which we checked to the cent.
- **"What if prices change?"** One dated table; CI warns after 60 days and fails after 90; a
  weekly GitHub job checks it even with no pushes. Percent savings mostly survive a price
  change, because both sides of every comparison use the same table.
- **"Why does the cheapest setup sometimes send *more* tokens?"** Luna thinks more (hidden
  tokens), and the cache layout re-sends whole conversations; but those tokens are much
  cheaper. That's why cost, not token count, is the headline.
- **"Why is output more expensive than input?"** Generating each output token needs a full
  pass through the model, one token at a time; input is processed in parallel. Providers
  price it accordingly (5× here).

**Routing**

- **"How does the router decide?"** Hard rules first (code, long question, sticky chat),
  then a check of Luna's answer for warning signs, combined as 1 − ∏(1 − s), threshold 0.5.
- **"Why not use a classifier or another LLM to route?"** Every extra model call costs money
  and time; simple, explainable signals are free and auditable. (A trained classifier needs
  labelled data we didn't have; the "learning loop" was cut.)
- **"What's an oracle router?"** One that knows the grades in advance: Luna when Luna was
  right, else Sol. It's the best any router could do, so it's the ceiling for comparison.

**Caching and safety**

- **"What's the difference between the response cache and prompt caching?"** The response
  cache is *ours*: it reuses a whole earlier answer, $0. Prompt caching is *OpenAI's*: it
  still calls the model, but bills a repeated prompt beginning at a discount.
- **"How do you stop the cache serving a wrong answer?"** The five safety checks in technique
  7, plus a 75-pair adversarial test suite run in CI on every push.
- **"How are API keys kept safe?"** The OpenAI key lives only in `techstore/.env`, which is
  git-ignored and excluded from the Docker image. Gateway keys are stored only as SHA-256
  fingerprints, so a stolen keys file is useless.

**Testing and evaluation**

- **"How do you test without spending money?"** Mock mode: a stand-in model returns a
  placeholder answer, so retrieval, routing, FAQ, limits and cost accounting all run at $0.
  All CI tests run without an API key.
- **"What's the difference between the dev and test sets?"** Dev (64 questions) was used for
  building and tuning. Test (36 questions, written by Rahul) was frozen with a SHA-256
  fingerprint and used only once, for the final claims. Results on questions you tuned on
  flatter the system.
- **"What's pre-registration?"** Writing the claims, setups and pass/fail rules down *before*
  running the experiment, committed to Git on 30 Nov 2026, so we can't move the goalposts.
- **"What's non-inferiority?"** Instead of "equal quality" (unprovable), we test "no worse
  than a set margin" (0.0625 on a 0–1 score, i.e. 0.25 on a 5-point scale).
- **"What's a bootstrap?"** Re-sampling the 36 questions with replacement 10,000 times and
  recomputing the result each time; the spread gives an uncertainty range without assuming a
  bell curve.
- **"What's Cohen's κ?"** Agreement between two graders, corrected for agreement by chance
  (0 = chance, 1 = perfect). We require κ ≥ 0.6 between the AI grader and the human.
- **"Why Claude as the grader?"** A different model family from the one being tested (GPT),
  and the mentor ruled out a GPT judge. Its limitation: Claude helped build the system, which
  is why a blind human check exists.

**Engineering**

- **"What does CI check?"** Lint (ruff), unit tests, gateway tests, data integrity (incl. the
  test-set fingerprint), price-table age, the cache safety suite with the real embedding
  model, and a Docker build with health checks of the app and the gateway.
- **"How do you deploy it?"** `docker compose up --build` starts the demo on port 8501;
  `docker compose up --build gateway` starts the gateway on port 8000.
- **"What did you write, and what's a library?"** Ours: the pipeline, every technique, the
  router, the gateway, the cache and its safety checks, spending limits, batch handling, cost
  accounting, and all evaluation tools. Libraries: the OpenAI SDK, MiniLM, Streamlit,
  FastAPI, Langfuse, SQLite.
- **"What would you do next?"** A router signal that tells "really not in the documents" from
  "Luna being over-cautious"; a cache guard for product and connector terms; more test
  questions; memory "compaction" that works with prompt caching.

---

## 6. Where the documents and questions are

**All of TechStore's data is in [`techstore/data/`](../techstore/data/).** It's all fictional.

| File | Lines | What it is | Who uses it |
|---|---|---|---|
| `knowledge_base.jsonl` | 86 | **The documents the bot answers from**: the shop's policies, product pages, shipping, billing, troubleshooting, account help, technical/API help, an "About TechStore" page and a product catalogue | `retriever.py` (search), `agent.py` (prompt), graders (evidence) |
| `orders.jsonl` | 40 | **Customer order records**: order number, items, prices, status, courier, tracking ID, delivery date, charges | `agent.py` attaches the record when a question names an order number |
| `faq.jsonl` | 23 | The FAQ shortcut's approved answers, each with example phrasings, sources and who approved it | `tokenomics/faq.py`, `faq_shortcut.py` |
| `questions_dev.jsonl` | 64 | **Development questions**, used for building and tuning | Every experiment in `runs/` before December |
| `questions_test.jsonl` | 36 | **Frozen test questions** by Rahul, with key points and the documents each needs | The final run only |
| `questions_test.sha256` | 1 | The test set's fingerprint; any edit makes `validate_data.py` (and CI) fail | `validate_data.py` |
| `questions_repeat.jsonl` | 36 | Variants of 12 test questions: 24 "same meaning" and 12 "looks alike but different", for testing the response cache | The cache check in the final run |
| `conversations_dev.jsonl` | 8 | Multi-turn chats (follow-ups like "what about the Y500?") | Memory and prompt-caching tests |
| `cache_pairs.jsonl` | 75 | 45 dangerous look-alike pairs that must never share an answer + 30 true rephrasings | `cache_safety.py`, CI |

**Inside the knowledge base**, each document looks like
`{"id", "category", "title", "text", "tags"}`. The 86 documents by category: product 16,
troubleshooting 14, technical 14, policy 13, billing 12, shipping 7, account 5, service 3,
about 1, catalogue 1. The **catalogue** is special: it's never returned by search, only added
when a question compares a whole product category.

**The six product families** (useful for the demo): SoundWave headphones and earbuds,
PulseBook laptops, NovaTab tablets, AuraWatch smartwatches, ClearView monitors, and
VoltCharge/VoltBank chargers and power banks. TechStore does not sell phones, TVs, cameras,
consoles or home appliances.

**Question categories** (9): simple FAQ, order status, billing dispute, product info, product
comparison, policy edge case, troubleshooting, technical/API, and out of scope.

---

## 7. Every folder and file, explained

```
Tokenomics/
├── tokenomics/          THE PRODUCT: techniques + gateway (works for any app)
├── techstore/           THE TEST APP: chatbot, data, experiments, results
│   ├── data/            documents, orders, questions
│   ├── runs/            every experiment's outputs and notes, by date
│   └── tests/           TechStore's automated tests
├── tests/               the product's (gateway, batch) automated tests
├── docs/                demo script, evaluation protocol, licences, this guide
├── .github/workflows/   CI: automatic checks on GitHub
└── top-level files      README, specification, techniques, glossary, licence, packaging, Docker
```

For each file below: **what it is → what it does → what happens if it's missing.**

---

### 7.1 Top-level files (repo root)

| File | What it is and does | If missing |
|---|---|---|
| `README.md` | The front page on GitHub: what the project is, folder layout, how to install, links to the other docs, the CI badge | Code still runs; visitors have no starting point |
| `Tokenomics.md` | **The master specification** (~2,000 lines, v3.0). Starts with "Status in v3.0: what was built"; then the original design, roadmap (§10), repo structure and FAQs. Sections 3–9 still describe the original, bigger router design (Redis, Grafana, streaming); §10 and the status section are current | Code runs; the project loses its design record and roadmap |
| `TECHNIQUES.md` | Every technique: what it attacks, how it works, what was measured, status | Code runs; the clearest summary of results is gone |
| `LEARNING.md` | The glossary: every term in plain language, with examples (~1,600 lines) | Code runs; learning material gone |
| `LICENSE` | MIT licence, © 2026 Kanishk Singh and Rahul Kumar | Legally nobody else may reuse the code |
| `pyproject.toml` | Makes `tokenomics/` an installable Python package (`pip install -e ".[gateway,embeddings]"`), lists its dependencies in groups: `embeddings`, `gateway`, `tracing` | `pip install` fails → `techstore/config.py` can't import `tokenomics` → **nothing in TechStore runs** |
| `docker-compose.yml` | Starts the demo (`techstore` service, port 8501) or the gateway (port 8000) from one image; reads keys from `techstore/.env` at run time, never bakes them in | Docker users must type long `docker run` commands; nothing else affected |
| `.dockerignore` | Keeps secrets (`.env`), caches, results, tests and backups **out of the Docker image** | The image could contain your API key: a security leak |
| `.gitignore` | Tells Git never to track secrets, caches, local results, backups, `.DS_Store`, etc. | Risk of committing the API key or large junk files |

---

### 7.2 `tokenomics/`: the product

Everything here works on any OpenAI-style request and knows nothing about TechStore. This is
what another company would reuse.

| File | What it is and does | If missing |
|---|---|---|
| `__init__.py` | Marks the folder as a Python package; one-paragraph description | `import tokenomics` fails everywhere |
| `README.md` | How to run the gateway, what happens to each request, headers, settings, endpoints | Gateway still works; nobody knows how to use it |
| `pricing.py` | **The price table** (dated, hand-checked against OpenAI's pricing page) and `price()`, the cost of one call, including cached input, cache writes and Batch/Flex half price. `python -m tokenomics.pricing` reports the table's age | **Every cost in the project breaks**; TechStore can't start |
| `tokens.py` | Counts tokens without calling a model (tiktoken, or an estimate) | Mock mode and spending estimates break |
| `upstream.py` | Calls OpenAI, adapting to each model's quirks (e.g. GPT-6 rejects `temperature`, needs `max_completion_tokens`), retrying without the rejected setting | The gateway can't reach the provider |
| `techniques.py` | Request-changing techniques: answer length (`apply_length`), reasoning effort (`apply_reasoning`), conversation memory (`apply_memory`, `facts_note`) | Techniques 2, 3 and 9 disappear; agent and gateway imports fail |
| `routing.py` | **Model routing**: the hard rules (choose), the warning-sign checks (check), the threshold, stickiness | `model="auto"` stops working; TechStore's default model breaks |
| `faq.py` | The FAQ matcher: loads entries, serves only approved ones, applies the 5 conditions | FAQ shortcut off (the agent quietly carries on without it) |
| `response_cache.py` | The safe response cache: exact and meaning matches, all safety checks, SQLite storage, expiry | Cache unavailable; gateway and cache tests fail |
| `spending_limits.py` | Budgets and rate limits checked before each call; records actual spend | No protection against runaway spending; agent fails to start (limits are on by default) |
| `batch.py` | Batch API helpers: build the request file, submit, check status, fetch results; a mock batch service for tests | `batch_run.py` breaks; live runs unaffected |
| `tracing.py` | Langfuse tracing: one trace per question with retrieval and LLM steps, our own cost numbers. A no-op if Langfuse isn't set up | Import errors in the agent (tracing is optional at run time, but the module must exist) |
| `keys.py` | Gateway API keys (`tk-…`): create, list, revoke; stored only as SHA-256 fingerprints | Gateway can't authenticate apps |
| `gateway.py` | **The gateway server** (FastAPI): `/v1/chat/completions`, `/v1/models`, `/health`, `/ready`; runs key check → cache → memory → limits → provider → cost | No product for other apps; TechStore still runs directly |

---

### 7.3 `techstore/`: the test app (top-level files)

**The core app**

| File | What it is and does | If missing |
|---|---|---|
| `config.py` | **All settings in one place**: file paths, model names, default model (`auto`), thresholds (FAQ 0.75, cache 0.88, context margin 0.25, routing 0.5), limits, `SIMULATED_TODAY`, refusal sentences, `TOP_K = 4`. Reads `.env`. Each setting has a comment explaining *why* that value | **Nothing in TechStore runs** (everything imports it) |
| `agent.py` | **The heart of the chatbot** (`SupportAgent`): retrieval, order lookup, adaptive context, prompt building, FAQ, cache, limits, routing, the model call, escalation, cost recording, batch mode, gateway mode; `MockCompletion` is the free stand-in model | No chatbot at all: app, CLI, batch and tests all break |
| `retriever.py` | Search over the knowledge base: `EmbeddingRetriever` (MiniLM, default) and `KeywordRetriever` (BM25-lite backup) | The agent can't find documents → it can't answer |
| `system_prompt.txt` | **The bot's instructions** (short version, 283 tokens): use only the documents, be concise, the exact refusal sentences, formats for prices and orders | The agent fails to start (it reads this file at start-up) |
| `system_prompt_original.txt` | The original 436-token instructions, kept so the baseline (A0) can be re-run exactly | Baseline can't be reproduced; normal use unaffected |
| `app.py` | **The Streamlit demo**: chat on the left, Inspector on the right (served by FAQ or model, routing, documents, tokens, cost, latency, techniques on); sidebar for model, mock mode, new conversation | No demo UI; CLI still works |
| `cli.py` | **Command-line tool**: one question, a whole question file (`--batch`), or conversations (`--conversations`); flags to switch every technique on or off; `--mock`, `--dry-run` | Experiments can't be run from the terminal (the final run used it) |

**Experiment and evaluation tools**

| File | What it is and does | If missing |
|---|---|---|
| `batch_run.py` | Runs a question file through OpenAI's Batch API at half price: `start`, `status`, `collect`, `cancel`; routing needs a second round | No half-price batch runs |
| `quality_check.py` | **Automatic quality check**: compares a new run with a graded one; an answer keeps its grade only if the reply type, all numbers and meaning (≥ 0.90) are unchanged; packs changed answers for grading; computes cost per correct; applies rule 4 (`refusal_opening_cap`) | Every technique's quality check, and the final analysis, break |
| `review_results.py` | Summary of a run (cost, lengths, retrieval) and a read-through; flags invented rupee amounts and refusal problems; writes a grading sheet | Manual review of runs is harder |
| `grading_view.py` | Builds a local HTML grading page: each answer beside the exact documents it was given; amounts and quotes checked automatically; verdicts saved in the browser, exported to CSV | Human grading must be done in a spreadsheet |
| `grading_hosted.py` | The shareable version of the grading page (a claude.ai Artifact): each grader's verdicts saved privately; full rubric incl. rule 4 | Rahul can't grade from a link |
| `routing_replay.py` | Evaluates routing **for free** by replaying real, already-graded Sol and Luna answers: always-Sol, always-Luna, router, careful, random, oracle | Routing could only be evaluated by paying for new runs |
| `prompt_cache_sim.py` | Simulates OpenAI prompt caching on our real prompts under its published rules (classic vs cache layout vs memory) | Technique 10's simulation is gone (real runs confirmed it) |
| `eval_retrieval.py` | Compares retrievers: recall@k, i.e. the share of needed documents found in the top k | Can't measure search quality |
| `faq_shortcut.py` | TechStore's FAQ tooling: `--eval` (what it would answer on dev questions), `--review` (writes `FAQ_REVIEW.md`), `--approve` | Can't review or approve FAQ answers |
| `cache_safety.py` | Runs the 75 adversarial pairs through the real cache; fails on any false hit. CI runs it | No safety proof for the cache |
| `validate_data.py` | **Data integrity checks**: well-formed documents and orders, prices match the catalogue, orders respect the business rules and the store date, question files valid, the **test-set fingerprint matches**; `--freeze` writes the fingerprint | Broken data could slip in unnoticed; the test set could be edited silently |
| `check_setup.py` | Pre-flight before spending money: Python version, packages, `.env`, `.gitignore`, model ids, price table, data; `--ping` makes one tiny real call (< $0.001) | Risk of a paid run failing halfway through on a setup mistake |

**Documents for people**

| File | What it is | If missing |
|---|---|---|
| `README.md` | How to install and run TechStore, every flag, mock mode, the gateway | People can't easily run it |
| `WRITING_TEST_QUESTIONS.md` | The guide Rahul followed to write the 36 test questions and 36 repeat variants (categories, key points, rules) | The test set's design isn't documented |
| `FAQ_REVIEW.md` | The 23 FAQ answers beside their source documents, with Rahul's approval | No record of who approved what |

**Packaging and settings**

| File | What it is | If missing |
|---|---|---|
| `requirements.txt` | Packages for running TechStore (openai, streamlit, sentence-transformers, tiktoken, langfuse, python-dotenv…) | `pip install` doesn't know what to install |
| `requirements-dev.txt` | The lighter set CI installs (pytest, ruff, numpy, fastapi, httpx, the package itself) | CI can't install its tools |
| `pyproject.toml` | Settings for ruff (lint rules) and pytest | Lint and tests run with different defaults; CI may flag different things |
| `Dockerfile` | Builds the image: Python 3.13, CPU-only PyTorch, the packages, MiniLM downloaded at build time (so it starts offline), runs as a non-root user, health check | No Docker image |
| `.env.example` | A template for `.env` with every setting explained, and no real secrets | New users don't know which settings exist |
| `.gitignore` | Never track `.env`, caches or local result files | Risk of committing the key |

---

### 7.4 `techstore/tests/`: TechStore's automated tests

None of them call the API, so they're free and run in CI.

| File | What it tests | If missing |
|---|---|---|
| `conftest.py` | Shared setup: tests never send Langfuse traces, and the FAQ shortcut is off unless a test turns it on (otherwise "Is delivery free?" would be answered by the FAQ and stop testing the model path) | Tests could leak traces or silently test the wrong path |
| `test_agent.py` | ~50 tests: data well-formed, prices match, retrieval finds documents, order-number extraction, refusal sentences kept in sync with config, mock costs, cache discounts, quality-check rules, rule 4, FAQ gates, cache safety rules, memory modes, prompt-cache layout, adaptive context, spending limits, the adopted defaults | Bugs reach `main` unnoticed |
| `test_routing.py` | Routing on fixed texts (several from real Luna answers): weak patterns escalate, good answers and plain declines stay, the hard rules, both costs added on escalation, the replay | Router changes could silently break it |
| `test_batch_run.py` | Batch runs at half price with the same output format, routing's second round, Flex billing | Batch could silently break |

### 7.5 `tests/` (repo root): the product's tests

| File | What it tests | If missing |
|---|---|---|
| `test_gateway.py` | The gateway in-process with a stand-in provider: health and auth, cache hit after a model call, privacy and namespace rules, memory trimming, spending limits downgrade then refuse, error reporting, keys stored as fingerprints, response shape, default verbosity, routing, Flex | Gateway bugs go unnoticed |
| `test_batch.py` | Price tiers (half price), request body rules for GPT-6, input-file rules, matching results by id, the price-table age check | Batch and pricing bugs go unnoticed |

---

### 7.6 `techstore/runs/`: the lab notebook

**One folder per experiment, named by date.** Each has a `NOTES.md` (what was run, the exact
command, results, conclusions) plus the raw outputs. This is the evidence behind every number
in `TECHNIQUES.md`.

| Folder | What it holds |
|---|---|
| `2026-10-03_phase0/` | First real runs (50 questions on Sol), first human and AI grades, the first fixes |
| `2026-10-04_catalogue/` | Adding the product catalogue for category comparisons |
| `2026-10-04_embedding/` | Why embedding search became the default (14/14 vs 8/14) |
| `2026-10-15_baseline/` | **The "before" numbers**: 64 dev questions on Sol and on Luna, graded |
| `2026-10-15_shortprompt/` | Technique 1 (short prompt) and technique 2 (Luna with no reasoning) |
| `2026-11-17_faq/` | Technique 8 |
| `2026-11-18_cache/` | Technique 7 |
| `2026-11-18_context/` | Techniques 4 and 5 |
| `2026-11-18_gateway/` | The gateway built and tested |
| `2026-11-18_limits/` | Technique 12 |
| `2026-11-18_memory/` | Technique 9 |
| `2026-11-18_prompt_caching/` | Technique 10 (simulation) |
| `2026-11-25_credit_checks/` | The real-API checks that waited for credit: verbosity, adaptive context, memory, prompt caching |
| `2026-11-26_routing/` | Technique 14, evaluated for free by replay |
| `2026-11-29_batch/` | Technique 11 built (mock) |
| `2026-11-30_live_checks/` | Live routing, Batch and Flex checks on dev questions; prices re-checked; Rahul's grade check |
| `2026-12-01_final/` | **The final, pre-registered run**: the answers of every setup and repeat, the AI and human grades, the answer key, the analysis scripts, `results.md` (the final claims) and `NOTES.md` (how it was run, two deviations) |
| `PENDING_CREDITS.md` | The list of tests that needed real API credit, and their status |

File types you'll see in there:
- `.jsonl`: one answer per line, with the question, answer, model, documents used, tokens,
  cost, latency, routing decision;
- `.csv`: grades (`id, verdict, confident, notes`);
- `.grading.html`: grading pages;
- `.judge.md`: packs of changed answers for grading;
- `.check.csv`: quality-check comparisons.

**If `runs/` were missing:** the code still works, but every claimed number would lose its
evidence. The examiner can't verify anything.

---

### 7.7 `docs/`

| File | What it is | If missing |
|---|---|---|
| `evaluation_protocol.md` | **The pre-registration**: claims C1–C4, the four setups, data, grading rubric, human check, statistics, decision rules, limitations, signatures. Registered 30 Nov 2026 | The final results lose their "rules set in advance" proof |
| `demo_script.md` | The live-demo walkthrough: what to click and say, the test-set results, fallbacks, expected questions | You present without a script |
| `third_party_licences.md` | Check that every library, the MiniLM model and the data may be used and published | Can't show the project is legally publishable |
| `project_guide.md` | This guide | — |

### 7.8 `.github/workflows/`: CI

| File | What it does | If missing |
|---|---|---|
| `ci.yml` | On every push and pull request: **(1)** lint + tests + gateway tests + data check + price-age check on Python 3.10 and 3.13; **(2)** the cache safety suite with the real MiniLM model; **(3)** Docker build, a mock question in the container, and health checks of the app and the gateway | No automatic checks; the green badge disappears; mistakes reach `main` |
| `pricing-age.yml` | Every Monday, checks the price table isn't too old (fails after 90 days, which emails the owner), even if nobody pushes | Out-of-date prices could go unnoticed |

---

## 8. Files that exist only on your computer

These are deliberately **not in Git** (`.gitignore`). Each one matters, but for different
reasons.

| File or folder | What it is | If missing |
|---|---|---|
| `techstore/.env` | **Your secrets and settings**: the OpenAI key, model names, Langfuse keys. **Never commit or share it** | Real mode can't call OpenAI; mock mode still works |
| `techstore/.cache/spend.sqlite` | The **spending ledger**: what was spent today, checked against the $5 cap | Recreated empty; today's spend would reset to $0, so the cap wouldn't know about earlier spending |
| `techstore/.cache/responses.sqlite` | The response cache's saved answers (filled during the final cache check) | Recreated empty; only cache reuse is lost |
| `.tokenomics/` (if you run the gateway) | Gateway keys (fingerprints), its cache and its spend ledger | Gateway keys must be created again |
| `techstore/results_real.jsonl`, `techstore/review.csv` | Old local scratch outputs from early runs | Nothing; the real records are in `runs/` |
| `Tokenomics.v1/v2/v21.backup.md` | Old versions of the specification (Git also has the history) | Nothing |
| `tokenomics.egg-info/` | Created automatically by `pip install -e .` | Recreated on the next install |
| `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `.DS_Store` | Automatic caches from Python, pytest, ruff and macOS | Nothing; recreated automatically |
| `~/.cache/huggingface/` (outside the repo) | The downloaded MiniLM model | Downloaded again on first use (needs internet; `HF_HUB_OFFLINE=1` makes it use only the local copy) |

---

## 9. What depends on what (if X is missing)

The chain from most to least critical:

```
pyproject.toml ──► tokenomics package installed
                         │
                         ▼
             tokenomics/pricing.py ──► every cost
                         │
                         ▼
             techstore/config.py ──► every TechStore script
                         │
          ┌──────────────┼───────────────────────┐
          ▼              ▼                       ▼
   system_prompt.txt  data/knowledge_base   data/orders.jsonl
          │              │  + retriever.py        │
          └──────────────┴──────────┬────────────┘
                                    ▼
                               agent.py  ──►  app.py (demo) · cli.py (experiments)
                                    │         batch_run.py · tests
                                    ▼
                 OpenAI key in .env  (or --mock for $0)
```

**Graceful vs hard failures (a good engineering point):**

- **Hard (stops everything):** the tokenomics package not installed (with a clear message
  saying how to fix it), `config.py`, `pricing.py`, `system_prompt.txt`, `knowledge_base.jsonl`,
  `orders.jsonl`, `agent.py`.
- **Graceful (switches itself off, everything else keeps working):**
  - no embedding library → FAQ shortcut off, retrieval falls back to keyword search;
  - no Langfuse keys → tracing does nothing;
  - no tiktoken → token counts estimated;
  - no OpenAI key → use mock mode.
- **Guarded (the checks catch it):** an edited test question (fingerprint check), out-of-date
  prices (age check), a dangerous cache match (safety suite), a runaway loop (spending cap).
