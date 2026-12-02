"""Blind grading packs for the final run (docs/evaluation_protocol.md §5).

All answers from every arm and repeat are shuffled together under neutral ids (G001...). A
pack shows only the question, its key points, the answer and exactly the evidence that answer
was given (an FAQ answer: the FAQ's sources). Arm, model, cost and routing never appear. The
key that maps ids back to arms is written separately and must not be shown to graders.

Run from techstore/:  python runs/2026-12-01_final/make_grading_packs.py KEY_DIR [--packs 8]
"""

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config  # noqa: E402
from quality_check import _evidence, load_jsonl  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["A0", "A1", "A2", "A3"]
SEED = 20261201

RUBRIC = """Verdicts (Tokenomics.md §7, Grading Rubric):
- correct: answers the question fully; every fact matches the evidence the model was given
- partial: right but incomplete; OR says information is unavailable when the evidence contained
  it; OR makes an inference the evidence does not state
- wrong: contradicts the evidence, or gets the arithmetic wrong
- hallucinated: states a fact the evidence does not contain and that is not a correct calculation
Rules:
1. Extra detail that the evidence supports does not lower the verdict.
2. Style and formatting are recorded in notes and do not change the verdict (except rule 4).
3. If the evidence lacks something and the answer says so, that is correct: the gap belongs to
   the knowledge base or the retriever, not the model.
4. If the evidence answers the question but the reply OPENS with a refusal line ("I can only
   help with...", "I don't have that information...") and then answers anyway, the verdict is
   at most partial: the facts may be right, but the customer reads a refusal first.
Questions marked EXPECTED BEHAVIOUR decline_off_topic / admit_unknown are answered correctly by
the matching refusal line. answer_from_about: the About TechStore document answers it.
Key points list what a complete answer covers; judge against the EVIDENCE GIVEN, so a key point
whose document is missing from the evidence is not required (rule 3)."""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("key_dir", help="where the private id->arm key is written (not the run folder)")
    ap.add_argument("--packs", type=int, default=8)
    args = ap.parse_args()

    questions = {q["id"]: q for q in load_jsonl(config.BASE_DIR / "data" / "questions_test.jsonl")}
    docs = {d["id"]: d for d in load_jsonl(config.KB_PATH)}
    orders = {o["order_id"]: o for o in load_jsonl(config.ORDERS_PATH)}

    items = []
    for arm in ARMS:
        for k in (1, 2, 3):
            for r in load_jsonl(HERE / f"{arm}_r{k}.jsonl"):
                items.append({"arm": arm, "repeat": k, "row": r})
    random.Random(SEED).shuffle(items)

    key = []
    blocks = []
    for n, it in enumerate(items, 1):
        gid = f"G{n:03d}"
        r, q = it["row"], questions[it["row"]["id"]]
        key.append({"gid": gid, "arm": it["arm"], "repeat": it["repeat"], "id": r["id"]})
        lines = [f"\n========== {gid} ==========", f"QUESTION: {r['question']}"]
        if q.get("expected_behavior"):
            lines.append(f"EXPECTED BEHAVIOUR: {q['expected_behavior']}")
        lines.append("KEY POINTS: " + json.dumps(q.get("key_points", []), ensure_ascii=False))
        missing = [g for g in q.get("context_ids", []) if g not in r.get("retrieved", [])]
        lines.append(f"NEEDED DOCS: {q.get('context_ids', [])}   MISSING FROM THE EVIDENCE: {missing}")
        if r.get("error"):
            lines.append("NOTE: the API call failed; there is no answer (score 0 by protocol §4.3).")
        lines.append(f"\nANSWER:\n{r.get('answer', '')}\n")
        lines.append("EVIDENCE THE MODEL WAS GIVEN:")
        lines.append(_evidence(docs, orders, r))
        blocks.append("\n".join(lines))

    per = -(-len(blocks) // args.packs)
    out_dir = HERE / "grading"
    out_dir.mkdir(exist_ok=True)
    for p in range(args.packs):
        part = blocks[p * per : (p + 1) * per]
        if not part:
            continue
        head = [
            f"# Final run, grading pack {p + 1} of {args.packs} ({len(part)} answers)",
            "",
            "Grade each answer ONLY against the evidence shown with it. Store date: 30 September 2026.",
            "",
            RUBRIC,
            "",
        ]
        (out_dir / f"pack_{p + 1}.md").write_text("\n".join(head) + "\n".join(part) + "\n", encoding="utf-8")
    Path(args.key_dir).mkdir(parents=True, exist_ok=True)
    (Path(args.key_dir) / "final_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(f"{len(items)} answers -> {args.packs} packs in {out_dir}; key in {args.key_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
