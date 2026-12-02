# Tokenomics

[![CI](https://github.com/kanishksingh23/Tokenomics/actions/workflows/ci.yml/badge.svg)](https://github.com/kanishksingh23/Tokenomics/actions/workflows/ci.yml)

Tokenomics cuts what an app pays for LLM calls without making answers worse: a set of
measured techniques (FAQ shortcut, safe response cache, spending limits, conversation memory,
prompt-caching layout, adaptive context, reasoning and answer-length control) behind one
OpenAI-compatible gateway, with model routing last. Every saving is checked for quality.

## Results

Measured on 36 frozen test questions that nobody tuned on, under rules registered before the run
([evaluation protocol](docs/evaluation_protocol.md), [full results](techstore/runs/2026-12-01_final/results.md)):

| Claim | Result |
|---|---|
| Cost at least 40% lower than always using the frontier model | ✅ **−89.6%** (95% CI 83.5–94.2%) |
| Answer quality no worse than a 0.0625 margin (0–1 score) | ✅ Holds on the human-graded repeat: −0.028 (90% CI −0.056 to 0.000); slightly worse than the baseline, not equal |
| Routing beats random routing at the same spend | ❌ Not supported on these questions |
| The response cache never serves a wrong saved answer | ❌ One false hit (an HDMI question got the USB-C answer) |

The token techniques alone saved 21.7% with identical quality; most of the saving comes from
answering with the cheaper model. Every technique, and what it measured: [TECHNIQUES.md](TECHNIQUES.md).

## Repository layout

| Folder | What it is |
|---|---|
| [`tokenomics/`](tokenomics/) | **The product**: the techniques (each works on any OpenAI-style request) and the gateway |
| [`techstore/`](techstore/) | **The test app**: a pretend electronics shop's support chatbot, its data, experiments and results |
| [`Tokenomics.md`](Tokenomics.md) | The full specification and roadmap (§10) |
| [`TECHNIQUES.md`](TECHNIQUES.md) | Every cost and token technique explained: what it attacks, how it works, what we measured |

Install the package once from the repo root: `pip install -e ".[gateway,embeddings]"`.
**Already have a copy from before 18 Nov 2026?** Run that once after `git pull`: the shared code
moved from `techstore/` into the `tokenomics/` package, and the TechStore scripts need it installed.

- **Run the gateway** (any OpenAI-compatible app switches with two settings):
  [tokenomics/README.md](tokenomics/README.md)
- **Run the TechStore chatbot**, directly or through the gateway: [techstore/README.md](techstore/README.md)

New to the terms used here? See the [learning guide](LEARNING.md): every concept in the project, explained in plain language.

Presenting the project? The live-demo walkthrough is [docs/demo_script.md](docs/demo_script.md). 

## Licence

Code: [MIT](LICENSE). TechStore is a **fictional** shop: its products, orders, policies and
contact details are invented for testing (addresses use the reserved `techstore.example`
domain). Licences of the libraries, the embedding model and the data are checked in
[docs/third_party_licences.md](docs/third_party_licences.md).
