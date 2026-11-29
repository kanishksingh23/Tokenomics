# Licences and ownership check

Checked 2026-11-29. The question this answers: **may we use, publish and host everything in
this repository?** Short answer: **yes.** Every component allows it. There is one small fix
for us (the copyright line, see "Action items" below), plus a few points to keep in mind.

A *licence* is the permission the owner of a piece of work gives others to use it. *Permissive*
licences (MIT, BSD, Apache) let anyone use, change and share the work, even commercially,
as long as the licence notice is kept. *Copyleft* licences (GPL family) also require that
anything built from the work be shared under the same licence. *Weak copyleft* (MPL) applies
that rule only to changes made to the licensed files themselves.

## 1. Our own code: MIT

`LICENSE` (repo root) and `pyproject.toml` both say MIT. Anyone may reuse the code, provided
the copyright notice stays with it. No file in the repo was copied from elsewhere: a search
for copyright headers, "adapted from" and licence notes found nothing outside our own files.

## 2. Python packages

Read from the installed packages' own metadata (Python's `importlib.metadata`), versions as
installed on 2026-11-29.

| Package | Used for | Licence |
|---|---|---|
| openai | API client (TechStore, gateway) | Apache-2.0 |
| streamlit | demo UI | Apache-2.0 |
| sentence-transformers | embedding search, FAQ shortcut, response cache | Apache-2.0 |
| torch (CPU build) | runs the embedding model | BSD-3-Clause, plus Apache-2.0 parts |
| transformers, huggingface-hub, tokenizers, safetensors | model loading | Apache-2.0 |
| tiktoken | token counting | MIT |
| langfuse | tracing client | MIT |
| numpy, scipy, scikit-learn, pandas | maths | BSD-3-Clause |
| fastapi, pydantic | gateway | MIT |
| uvicorn, starlette, httpx | gateway server and HTTP | BSD-3-Clause |
| python-dotenv | loads `.env` | BSD-3-Clause |
| protobuf | pinned for streamlit and langfuse | BSD-3-Clause |
| brotli | needed by openai 3.x | MIT |
| pytest, ruff | tests and linting (development only) | MIT |

**Indirect dependencies (the packages these pull in):** we scanned all 96 packages in the
runtime tree for copyleft, unknown or missing licences. No GPL, LGPL or AGPL licence turned up.
Two packages use MPL-2.0 (weak copyleft):

- `certifi` (the list of trusted HTTPS certificates);
- `tqdm` (progress bars, MIT and MPL-2.0).

Using them unmodified, as we do, puts no obligation on our code.

**Not used:** the CUDA (NVIDIA GPU) build of torch, whose libraries carry NVIDIA's own terms.
The Dockerfile installs the CPU-only build.

## 3. The embedding model

`sentence-transformers/all-MiniLM-L6-v2`, used by the retriever, the FAQ shortcut, the response
cache and `quality_check.py`. Its model card (the README published with the model on Hugging
Face, read from the local download) gives the licence as **Apache-2.0**.

Caveat, for anything beyond a college project: the model card lists its training datasets,
and some of them (MS MARCO, for example) have their own non-commercial terms. There is open
debate about whether such terms carry over to a model trained on the data. This doesn't affect
a non-commercial project. A commercial product would need its own legal check, or a model
trained only on permissively licensed data.

## 4. Our data

| File | Where it came from | Status |
|---|---|---|
| `knowledge_base.jsonl` (86 docs), `orders.jsonl` | written for this project (with Claude, see `WRITING_TEST_QUESTIONS.md`), reviewed by us | ours |
| `questions_dev.jsonl`, `conversations_dev.jsonl`, `faq.jsonl`, `cache_pairs.jsonl` | written for this project | ours |
| `questions_test.jsonl`, `questions_repeat.jsonl` | written by Rahul (Gemini for phrasing ideas only) | ours |
| `runs/` (model answers, grades) | outputs of OpenAI models on our questions | ours (see below) |
| `tokenomics/pricing.py` price table | facts from OpenAI's public pricing page | facts, not copyrightable |

Checked in the knowledge base:

- **The store is fictional.** Product names are invented (SoundWave, PulseBook, NovaTab,
  AuraWatch, VoltCharge, ClearView).
  - The only real brand is "Intel Core Ultra", used in three laptop specs. Naming a real
    product to describe it is allowed (*nominative use*).
  - An invented name may happen to match some real company's brand. That's harmless in a
    non-commercial demo that sells nothing. The README now says the store is fictional.
- **No real contact details.** The only web addresses and emails use `techstore.example`. That
  domain is reserved for examples and can never belong to anyone (RFC 2606). There are no
  phone numbers.
- **No real people or customers.** The orders are invented.

**AI-written text.** Anthropic's terms (Claude), Google's terms (Gemini) and OpenAI's terms all
leave ownership of what their models write with the user. None of them stops us publishing it.
OpenAI's terms do forbid using its outputs to build a competing model. We train no model, so
this doesn't apply. Separately, many universities ask students to disclose AI use. The project
already records it: `WRITING_TEST_QUESTIONS.md` says which model wrote what, and the
pre-registration (`docs/evaluation_protocol.md`) does the same for grading.

## 5. Services

| Service | What we send | Note |
|---|---|---|
| OpenAI API | TechStore questions and fictional knowledge-base text | no personal data; the key stays in `techstore/.env` (git-ignored) |
| Langfuse Cloud | the same questions and answers, plus token counts and cost | no personal data; tracing can be turned off (`LANGFUSE_TRACING=off`) |
| Hugging Face (model download; Spaces if we host the demo) | nothing; we only download | Spaces hosting allows public demos of permissively licensed code |
| GitHub (repo, CI) | the code | public repo; secrets never committed (scanned before every push) |

**The Docker image** starts from `python:3.13-slim` (Debian Linux). That base contains GPL
programs such as bash. That's normal and allowed. It would matter only if we handed out the
built image itself, and then Debian's published source covers it. Hugging Face Spaces builds
the image from our Dockerfile, so we hand out nothing.

## Action items

1. **Copyright line (our decision).** `LICENSE` names only Kanishk Singh. Rahul's PR
   contributions (test set, repeat set, FAQ review, retriever dropdown) are also under MIT,
   because contributions to an MIT project are, by convention, made under the same licence. To credit
   both, change the line to `Copyright (c) 2026 Kanishk Singh and Rahul <surname>` (Rahul's
   full name is needed), or to `Kanishk Singh and contributors`.
2. **Re-check before adding a dependency.** Look up its licence on PyPI. Avoid GPL/AGPL in
   `tokenomics/`, because a GPL dependency would require the whole product package to be
   GPL-compatible.

## How this was checked

- Package licences: `importlib.metadata` on the installed packages (License-Expression, License
  and classifier fields). The dependency tree was followed from `requirements.txt` and
  `pyproject.toml`. Re-check with `pip install pip-licenses && pip-licenses --order=license`.
- Model: the `license:` field of the model card in the local Hugging Face cache.
- Data: searched the knowledge base for real brand names, web addresses, emails and phone
  numbers.
- Code: searched for copyright headers and "adapted from" or "copied from" notes.

This is a careful check by students, not legal advice.
