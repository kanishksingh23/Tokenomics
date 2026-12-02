"""Human check of the final run (docs/evaluation_protocol.md §5) and the C2 decision it implies.

Rahul grades alone (NOTES.md, "Deviation: one human grader saw the AI results"), so his verdicts
stand in for the "joint human verdicts". Rubric rule 4 is applied to them as to the AI's.

- Cohen's κ between the AI verdicts and Rahul's on the 72 core answers (repeat 1 of A0 and A3).
- κ ≥ 0.6: the AI grades are used for every analysis (results_ai.md).
- κ < 0.6: C2 is decided on the human verdicts for repeat 1 (A0 vs A3), with the same method as
  analyze_final.py (paired by question, 90% bootstrap CI, 10,000 resamples, seed 0); the AI
  results are reported as secondary, with κ stated.

Run from techstore/:
    python runs/2026-12-01_final/analyze_human.py --out runs/2026-12-01_final/results_human.md
"""

import argparse
import csv
import json
import math
import random
import statistics as st
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config  # noqa: E402
from quality_check import load_jsonl, refusal_opening_cap  # noqa: E402

HERE = Path(__file__).resolve().parent
GR = HERE / "grading"
SCORE = {"correct": 1.0, "partial": 0.5, "wrong": 0.0, "hallucinated": 0.0}
DELTA = 0.0625
KAPPA_MIN = 0.6
B = 10_000


def pct(xs, q):
    xs = sorted(xs)
    i = (len(xs) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def kappa(pairs):
    n = len(pairs)
    cats = {c for p in pairs for c in p}
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in cats) / n / n
    return po, pe, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def c2(verdict, qids):
    """verdict: (arm, qid) -> verdict, repeat 1 only."""
    d = [SCORE[verdict[("A3", q)]] - SCORE[verdict[("A0", q)]] for q in qids]
    md, sd = st.mean(d), st.stdev(d)
    rng = random.Random(0)
    bd = [st.mean(rng.choice(d) for _ in d) for _ in range(B)]
    lo, hi = pct(bd, 0.05), pct(bd, 0.95)
    se = sd / math.sqrt(len(d))
    try:
        from scipy import stats  # noqa: PLC0415

        tcrit = stats.t.ppf(0.95, len(d) - 1)
        nz = [x for x in d if x]
        wil = stats.wilcoxon(nz).pvalue if nz else float("nan")
    except ImportError:
        tcrit, wil = 1.69, float("nan")
    decision = "HOLDS" if lo > -DELTA else ("FAILS" if hi < -DELTA else "INCONCLUSIVE")
    return {
        "a0": st.mean(SCORE[verdict[("A0", q)]] for q in qids),
        "a3": st.mean(SCORE[verdict[("A3", q)]] for q in qids),
        "d": md,
        "sd": sd,
        "lo": lo,
        "hi": hi,
        "tlo": md - tcrit * se,
        "thi": md + tcrit * se,
        "wil": wil,
        "decision": decision,
        "counts": {a: Counter(verdict[(a, q)] for q in qids) for a in ("A0", "A3")},
        "diff": [(q, x) for q, x in zip(qids, d, strict=False) if x],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--human", default=str(GR / "human_grades_rahul.csv"))
    ap.add_argument("--out", default=str(HERE / "results_human.md"))
    args = ap.parse_args()

    questions = {q["id"]: q for q in load_jsonl(config.BASE_DIR / "data" / "questions_test.jsonl")}
    qids = sorted(questions)
    key = {e["gid"]: e for e in json.load(open(GR / "key.json", encoding="utf-8"))}
    sets = json.load(open(GR / "human_set.json", encoding="utf-8"))
    core, extra = sets["core_72"], sets["extra_not_confident"]
    ai = {r["gid"].strip(): r for r in csv.DictReader(open(GR / "ai_grades.csv", encoding="utf-8"))}
    human = {r["id"].strip(): r for r in csv.DictReader(open(args.human, encoding="utf-8-sig"))}
    answers = {}
    for gid, e in key.items():
        for r in load_jsonl(HERE / f"{e['arm']}_r{e['repeat']}.jsonl"):
            if r["id"] == e["id"]:
                answers[gid] = r.get("answer", "")
                break

    missing = sorted((set(core) | set(extra)) - set(human))
    assert not missing, f"human grades missing for {missing[:5]}"

    def final(src, gid):
        e = key[gid]
        v = src[gid]["verdict"].strip().lower()
        return refusal_opening_cap(answers[gid], questions[e["id"]].get("expected_behavior"), v)

    capped = [g for g in human if final(human, g) != human[g]["verdict"].strip().lower()]
    pairs_core = [(final(ai, g), final(human, g)) for g in core]
    pairs_all = [(final(ai, g), final(human, g)) for g in core + extra]
    po, pe, k = kappa(pairs_core)
    po_all, _, k_all = kappa(pairs_all)

    rep1 = lambda src: {(key[g]["arm"], key[g]["id"]): final(src, g) for g in core}  # noqa: E731
    hum, aic = c2(rep1(human), qids), c2(rep1(ai), qids)

    out = []
    w = out.append
    w("# Final run: human check and the C2 decision\n")
    w(
        f"Human grader: Rahul, alone (see NOTES.md). {len(core) + len(extra)} answers graded "
        f"({len(core)} core + {len(extra)} the AI marked not confident). Rule 4 capped "
        f"{len(capped)} of his verdicts.\n"
    )
    w("## Agreement (§5)\n")
    w(
        f"- **Core 72 (repeat 1 of A0 and A3): Cohen's κ = {k:.2f}** "
        f"(raw agreement {po:.1%}; agreement expected by chance {pe:.1%})"
    )
    w(f"- All {len(pairs_all)} human-checked answers: κ = {k_all:.2f}, raw agreement {po_all:.1%}")
    w(f"- Core 72, AI × human: {dict(Counter(pairs_core))}")
    w(
        f"- **κ {'≥' if k >= KAPPA_MIN else '<'} {KAPPA_MIN}**: "
        + (
            "the AI grades are used for every analysis (results_ai.md)."
            if k >= KAPPA_MIN
            else "by the registered rule, **C2 is decided on the human verdicts for repeat 1 (A0 vs A3)**; "
            "the AI results (all 3 repeats, results_ai.md) are secondary."
        )
        + "\n"
    )

    for title, r in (
        (
            "C2 on the human verdicts, repeat 1 (decides)"
            if k < KAPPA_MIN
            else "C2 on the human verdicts, repeat 1 (secondary)",
            hum,
        ),
        ("For comparison: C2 on the AI verdicts, same 72 answers", aic),
    ):
        w(f"## {title}\n")
        w(
            f"- Mean score A0 **{r['a0']:.3f}** {dict(r['counts']['A0'])}, "
            f"A3 **{r['a3']:.3f}** {dict(r['counts']['A3'])}"
        )
        w(f"- Mean d = A3 − A0: **{r['d']:+.4f}** (SD {r['sd']:.3f}); questions that differ: {r['diff']}")
        w(
            f"- 90% bootstrap CI **{r['lo']:+.4f} to {r['hi']:+.4f}**; "
            f"paired t 90% CI {r['tlo']:+.4f} to {r['thi']:+.4f}; Wilcoxon p = {r['wil']:.3f}"
        )
        w(f"- **C2 {r['decision']}** (needs the lower end > −{DELTA})\n")

    w("## Every disagreement\n")
    w("| Id | Arm | Repeat | Question | AI | Human | AI grader's note |")
    w("|---|---|---|---|---|---|---|")
    for g in core + extra:
        a, h = final(ai, g), final(human, g)
        if a != h:
            e = key[g]
            note = (ai[g].get("notes") or "").replace("|", "/")
            w(f"| {g} | {e['arm']} | {e['repeat']} | {e['id']} | {a} | {h} | {note} |")
    Path(args.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:16]))
    print(f"\nwritten: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
