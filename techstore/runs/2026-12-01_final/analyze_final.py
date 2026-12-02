"""Analysis of the final run, exactly as pre-registered (docs/evaluation_protocol.md §6).

Inputs: the arm files A{0..3}_r{1..3}.jsonl, the blind key (gid -> arm, repeat, question) and
the grades CSV (gid, verdict[, confident, notes]). Rubric rule 4 is applied automatically.

Run from techstore/:
  python runs/2026-12-01_final/analyze_final.py KEY.json GRADES.csv [--out results.md]
"""

import argparse
import csv
import json
import math
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config  # noqa: E402
from quality_check import load_jsonl, refusal_opening_cap  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["A0", "A1", "A2", "A3"]
K = (1, 2, 3)
SCORE = {"correct": 1.0, "partial": 0.5, "wrong": 0.0, "hallucinated": 0.0}
DELTA = 0.0625
B = 10_000


def pct(xs, q):
    xs = sorted(xs)
    i = (len(xs) - 1) * q
    lo, hi = math.floor(i), math.ceil(i)
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("key")
    ap.add_argument("grades")
    ap.add_argument("--out", default=str(HERE / "results.md"))
    args = ap.parse_args()

    questions = {q["id"]: q for q in load_jsonl(config.BASE_DIR / "data" / "questions_test.jsonl")}
    qids = sorted(questions)
    rows = {(a, k): {r["id"]: r for r in load_jsonl(HERE / f"{a}_r{k}.jsonl")} for a in ARMS for k in K}
    key = {e["gid"]: e for e in json.load(open(args.key, encoding="utf-8"))}
    raw = {r["gid"].strip(): r for r in csv.DictReader(open(args.grades, encoding="utf-8"))}

    verdict = {}  # (arm, k, qid) -> verdict after rule 4
    capped = []
    for gid, e in key.items():
        r = rows[(e["arm"], e["repeat"])][e["id"]]
        if r.get("error"):
            v = "wrong"  # §4.3: a failed question scores 0
        else:
            v0 = raw[gid]["verdict"].strip().lower()
            v = refusal_opening_cap(r.get("answer", ""), questions[e["id"]].get("expected_behavior"), v0)
            if v != v0:
                capped.append(gid)
        verdict[(e["arm"], e["repeat"], e["id"])] = v
    missing = [(a, k, q) for a in ARMS for k in K for q in qids if (a, k, q) not in verdict]
    assert not missing, f"ungraded answers: {missing[:5]}"

    def cost(a, k, q):
        r = rows[(a, k)][q]
        return float(r.get("cost_usd_standard") or r.get("cost_usd") or 0.0)

    # Per-question means over the 3 repeats.
    qcost = {a: {q: st.mean(cost(a, k, q) for k in K) for q in qids} for a in ARMS}
    qscore = {a: {q: st.mean(SCORE[verdict[(a, k, q)]] for k in K) for q in qids} for a in ARMS}

    out = []
    w = out.append
    w("# Final run: results\n")
    w(
        f"36 test questions × 4 arms × 3 repeats = {len(key)} answers. Commit "
        f"`{(HERE / 'COMMIT').read_text().strip()[:7]}`. Rule 4 capped {len(capped)} verdict(s).\n"
    )

    # ---------------- C1
    rng = random.Random(0)

    def red(sample):
        a0 = sum(qcost["A0"][q] for q in sample)
        return 1 - sum(qcost["A3"][q] for q in sample) / a0 if a0 else 0.0

    point = red(qids)
    boots = [red([rng.choice(qids) for _ in qids]) for _ in range(B)]
    lo95, hi95 = pct(boots, 0.025), pct(boots, 0.975)
    c1 = lo95 >= 0.40
    w("## C1: cost (primary)\n")
    w(
        f"- A0 total (mean of 3 repeats): **${sum(qcost['A0'].values()):.4f}**; "
        f"A3: **${sum(qcost['A3'].values()):.4f}**"
    )
    w(f"- Reduction **{point:.1%}**, 95% bootstrap CI **{lo95:.1%} to {hi95:.1%}**")
    w(f"- **C1 {'HOLDS' if c1 else 'FAILS'}** (needs the lower end ≥ 40%)\n")

    # ---------------- C2
    d = [qscore["A3"][q] - qscore["A0"][q] for q in qids]
    md = st.mean(d)
    rng = random.Random(0)
    bd = [st.mean(rng.choice(d) for _ in d) for _ in range(B)]
    lo90, hi90 = pct(bd, 0.05), pct(bd, 0.95)
    sd = st.stdev(d)
    se = sd / math.sqrt(len(d))
    try:
        from scipy import stats  # noqa: PLC0415

        tcrit = stats.t.ppf(0.95, len(d) - 1)
        nz = [x for x in d if x != 0]
        wil = stats.wilcoxon(nz).pvalue if nz else float("nan")
    except ImportError:
        tcrit, wil = 1.69, float("nan")
    c2 = lo90 > -DELTA
    w("## C2: quality, non-inferiority (primary)\n")
    w(
        f"- Mean score A0 **{st.mean(qscore['A0'].values()):.3f}**, "
        f"A3 **{st.mean(qscore['A3'].values()):.3f}**"
    )
    w(f"- Mean d = A3 − A0: **{md:+.4f}** (SD {sd:.3f})")
    w(
        f"- 90% bootstrap CI **{lo90:+.4f} to {hi90:+.4f}** (decides); "
        f"paired t 90% CI {md - tcrit * se:+.4f} to {md + tcrit * se:+.4f}"
    )
    w(f"- Wilcoxon signed-rank p = {wil:.3f} (robustness)")
    w(
        f"- **C2 {'HOLDS' if c2 else ('FAILS' if hi90 < -DELTA else 'INCONCLUSIVE')}** "
        f"(needs the lower end > −{DELTA})\n"
    )

    # ---------------- per arm
    w("## Every arm\n")
    w(
        "| Arm | Cost (mean/repeat) | Correct | Partial | Wrong | Halluc. | Errors | Score | "
        "Cost per correct | In tok/q | Out tok/q | Reasoning/q | p50 s | p90 s |"
    )
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for a in ARMS:
        vs = Counter(verdict[(a, k, q)] for k in K for q in qids)
        allr = [rows[(a, k)][q] for k in K for q in qids]
        tot = sum(cost(a, k, q) for k in K for q in qids)
        errs = sum(1 for r in allr if r.get("error"))
        lat = sorted(float(r.get("latency_ms") or 0) / 1000 for r in allr)
        cpc = tot / vs["correct"] if vs["correct"] else float("nan")
        w(
            f"| {a} | ${tot / 3:.4f} | {vs['correct']} | {vs['partial']} | {vs['wrong'] - errs} | "
            f"{vs['hallucinated']} | {errs} | {st.mean(qscore[a].values()):.3f} | ${cpc:.6f} | "
            f"{st.mean(r['prompt_tokens'] for r in allr):.0f} | "
            f"{st.mean(r['completion_tokens'] for r in allr):.0f} | "
            f"{st.mean(r.get('reasoning_tokens') or 0 for r in allr):.0f} | "
            f"{pct(lat, 0.5):.2f} | {pct(lat, 0.9):.2f} |"
        )
    w("\nCounts are over all 3 repeats (108 answers per arm).\n")

    # ---------------- routing: R and O (per repeat, then averaged)
    w("## Routing (C3, exploratory)\n")
    r_cost, r_score, o_cost, o_score, n_esc, a3c, a3s = [], [], [], [], [], [], []
    for k in K:
        a3 = rows[("A3", k)]
        esc = [q for q in qids if a3[q].get("escalated") or (a3[q].get("route_tier") == "frontier")]
        n_esc.append(len(esc))
        rng = random.Random(k)
        dc, ds = [], []
        for _ in range(B):
            pick = set(rng.sample(qids, len(esc)))
            dc.append(
                sum(cost("A2", k, q) + cost("A1", k, q) if q in pick else cost("A2", k, q) for q in qids)
            )
            ds.append(sum(SCORE[verdict[("A1" if q in pick else "A2", k, q)]] for q in qids))
        r_cost.append(st.mean(dc))
        r_score.append(st.mean(ds))
        oc = os_ = 0.0
        for q in qids:
            if verdict[("A2", k, q)] == "correct":
                oc += cost("A2", k, q)
                os_ += 1
            else:
                oc += cost("A1", k, q)
                os_ += SCORE[verdict[("A1", k, q)]]
        o_cost.append(oc)
        o_score.append(os_)
        a3c.append(sum(cost("A3", k, q) for q in qids))
        a3s.append(sum(SCORE[verdict[("A3", k, q)]] for q in qids))
    a1c = st.mean(sum(cost("A1", k, q) for q in qids) for k in K)
    cap = (a1c - st.mean(a3c)) / (a1c - st.mean(o_cost)) if a1c != st.mean(o_cost) else float("nan")
    w("| Per repeat (mean of 3) | Cost | Score (of 36) |")
    w("|---|---|---|")
    w(f"| A3 Tokenomics | ${st.mean(a3c):.4f} | {st.mean(a3s):.2f} |")
    w(f"| R random, same number sent to Sol | ${st.mean(r_cost):.4f} | {st.mean(r_score):.2f} |")
    w(f"| O oracle | ${st.mean(o_cost):.4f} | {st.mean(o_score):.2f} |")
    w(
        f"| A1 always Sol | ${a1c:.4f} | "
        f"{st.mean(sum(SCORE[verdict[('A1', k, q)]] for q in qids) for k in K):.2f} |"
    )
    w(
        f"| A2 always Luna | ${st.mean(sum(cost('A2', k, q) for q in qids) for k in K):.4f} | "
        f"{st.mean(sum(SCORE[verdict[('A2', k, q)]] for q in qids) for k in K):.2f} |"
    )
    w(f"\nSent to Sol by A3 per repeat: {n_esc}. Share of the oracle's saving captured: **{cap:.0%}**.\n")

    # ---------------- secondary comparisons
    w("## Other comparisons (exploratory)\n")
    for a, b, label in (
        ("A1", "A0", "token techniques alone (A1 vs A0)"),
        ("A2", "A0", "Luna + techniques vs baseline"),
        ("A2", "A1", "Luna vs Sol, both with techniques"),
        ("A3", "A1", "full system vs Sol + techniques"),
    ):
        ca, cb = sum(qcost[a].values()), sum(qcost[b].values())
        w(
            f"- {label}: cost {1 - ca / cb:+.1%} saving; "
            f"score {st.mean(qscore[a].values()) - st.mean(qscore[b].values()):+.3f}"
        )
    w("")

    # ---------------- FAQ
    faq = [(k, q) for k in K for q in qids if rows[("A3", k)][q].get("served_by") == "faq"]
    bad = [
        (k, q, verdict[("A3", k, q)]) for k, q in faq if verdict[("A3", k, q)] in ("wrong", "hallucinated")
    ]
    w("## FAQ shortcut (C4, exploratory)\n")
    w(
        f"- A3 answers served by the FAQ: {len(faq)} of 108; verdicts: "
        f"{dict(Counter(verdict[('A3', k, q)] for k, q in faq))}"
    )
    w(f"- **Safety failures (wrong/hallucinated FAQ answers): {len(bad)}** {bad if bad else ''}\n")

    # ---------------- per category
    w("## Per category (descriptive; 3–5 questions each)\n")
    cats = defaultdict(list)
    for q in qids:
        cats[questions[q]["category"]].append(q)
    w("| Category | n | A0 score | A3 score | A0 cost | A3 cost |")
    w("|---|---|---|---|---|---|")
    for c, qs in sorted(cats.items()):
        w(
            f"| {c} | {len(qs)} | {st.mean(qscore['A0'][q] for q in qs):.2f} | "
            f"{st.mean(qscore['A3'][q] for q in qs):.2f} | "
            f"${sum(qcost['A0'][q] for q in qs):.4f} | ${sum(qcost['A3'][q] for q in qs):.4f} |"
        )
    w("")

    # ---------------- repeat variation
    w("## Repeat-to-repeat variation\n")
    for a in ARMS:
        ch = sum(1 for q in qids if len({verdict[(a, k, q)] for k in K}) > 1)
        w(f"- {a}: verdict differs between repeats on {ch} of 36 questions")
    w("")
    if capped:
        w(f"Rule 4 capped: {', '.join(capped)}\n")

    Path(args.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
