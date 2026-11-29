"""Technique 11: run a question file through OpenAI's Batch API at half price.

The same pipeline as `cli.py --batch` (FAQ shortcut, retrieval, adaptive context, prompt,
verbosity, routing), but the model calls go out as one batch and come back within 24 hours.
Output is the same JSONL as `cli.py --batch --out`, so `quality_check.py` works unchanged.
Every answer records `cost_usd` (what the batch cost, half price) and `cost_usd_standard`
(what the same tokens cost live), so results stay comparable with live runs.

    python batch_run.py start --batch data/questions_dev.jsonl --out runs/<date>_batch/sol.jsonl
    python batch_run.py status --out runs/<date>_batch/sol.jsonl
    python batch_run.py collect --out runs/<date>_batch/sol.jsonl   # when status says completed
    python batch_run.py cancel --out runs/<date>_batch/sol.jsonl

    python batch_run.py start --mock --batch data/questions_dev.jsonl --out /tmp/x.jsonl
        # mock: a stand-in batch service answers at once; start runs to the end, no cost

With `--model auto` (routing), escalations need a second batch round: `collect` submits it,
and a later `collect` finishes. Not traced in Langfuse (no live calls happen).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

os.environ.setdefault("LANGFUSE_TRACING", "off")

import config  # noqa: E402
from agent import Answer, SupportAgent  # noqa: E402
from tokenomics import batch  # noqa: E402
from tokenomics.spending_limits import estimate_cost  # noqa: E402
from tokenomics.tokens import count_tokens, prompt_tokens  # noqa: E402

SETTINGS = ("model", "retriever", "top_k", "reasoning_effort", "verbosity", "system_prompt",
            "context_margin", "no_faq")


def state_path(out: str) -> Path:
    return Path(out).with_suffix(".batch_state.json")


def build_agent(s: dict, mock: bool) -> SupportAgent:
    return SupportAgent(model=s["model"], retriever_mode=s["retriever"], top_k=s["top_k"],
                        mock=mock, reasoning_effort=s["reasoning_effort"],
                        system_prompt=s["system_prompt"], verbosity=s["verbosity"],
                        faq=False if s["no_faq"] else None, cache=False,
                        context_margin=s["context_margin"], defer_calls=True)


def mock_respond(body: dict) -> dict:
    """A stand-in answer with realistic token counts (output length assumed)."""
    question = next((m["content"] for m in reversed(body["messages"]) if m["role"] == "user"), "")
    text = f"[MOCK BATCH RESPONSE - no model was called] A real answer to: {question[-120:]}"
    filler = " (placeholder standing in for a real answer)"
    while count_tokens(text) < config.MOCK_OUTPUT_TOKENS:
        text += filler
    pt = prompt_tokens(body["messages"])
    return {"object": "chat.completion", "model": body["model"],
            "choices": [{"index": 0, "message": {"role": "assistant", "content": text},
                         "finish_reason": "stop"}],
            "usage": {"prompt_tokens": pt, "completion_tokens": config.MOCK_OUTPUT_TOKENS,
                      "total_tokens": pt + config.MOCK_OUTPUT_TOKENS}}


def submit_round(st: dict, agent: SupportAgent, client, pending: dict[str, dict], rnd: int) -> None:
    """Group pending requests by model (one model per batch file), check the spending cap
    for the whole round, write the files and submit them."""
    by_model: dict[str, list[tuple[str, dict]]] = {}
    for qid, req in pending.items():
        by_model.setdefault(req["model"], []).append((qid, req))
    estimate = sum(0.5 * estimate_cost(r["model"], r["messages"], config.EXPECTED_OUTPUT_TOKENS)
                   for r in pending.values())
    if agent.limits is not None:
        decision = agent.limits.check(None, next(iter(by_model)), lambda m: estimate)
        if decision.action == "refuse":
            raise SystemExit(f"not submitted: {decision.reason} (this round ≈ ${estimate:.4f})")
    for model, items in by_model.items():
        path = Path(st["out"]).with_suffix(f".r{rnd}.{model}.input.jsonl")
        size = batch.write_input(path, [(qid, batch.chat_body(req, config.MAX_TOKENS))
                                        for qid, req in items])
        bid = batch.submit(client, path, metadata={"tokenomics": Path(st["out"]).stem,
                                                   "round": str(rnd)})
        st["rounds"].append({"round": rnd, "model": model, "batch_id": bid, "input": str(path),
                             "ids": [qid for qid, _ in items], "collected": False,
                             "requests": {qid: req for qid, req in items}})
        print(f"round {rnd}: submitted {len(items)} requests to {model} as {bid} "
              f"({size / 1024:.0f} KB)", file=sys.stderr)
    print(f"round {rnd}: estimated cost ≈ ${estimate:.4f} at batch prices", file=sys.stderr)


def save(st: dict) -> None:
    state_path(st["out"]).write_text(json.dumps(st, ensure_ascii=False, indent=1))


def load(out: str) -> dict:
    p = state_path(out)
    if not p.exists():
        raise SystemExit(f"no batch run for {out} (expected {p})")
    return json.loads(p.read_text())


def start(args, client=None) -> dict:
    s = {k: getattr(args, k) for k in SETTINGS}
    agent = build_agent(s, args.mock)
    if config.VIA_GATEWAY and not args.mock:
        raise SystemExit("batch runs go straight to OpenAI: the Tokenomics gateway has no Batch API")
    rows = [json.loads(line) for line in open(args.batch, encoding="utf-8") if line.strip()]
    if len({r["id"] for r in rows}) != len(rows):
        raise SystemExit("every question needs a unique id (it becomes the batch custom_id)")
    st = {"out": args.out, "source": args.batch, "settings": s, "mock": args.mock,
          "created": time.strftime("%Y-%m-%d %H:%M:%S"), "rows": rows, "records": {}, "rounds": []}
    pending = {}
    for row in rows:
        res = agent.ask(row["question"], session_id=Path(args.out).stem)
        if res.deferred_request is not None:
            pending[row["id"]] = res.deferred_request
        st["records"][row["id"]] = asdict(res)
    served = len(rows) - len(pending)
    print(f"{len(rows)} questions: {len(pending)} go to the batch, {served} answered without a "
          f"model (FAQ shortcut or spending limit)", file=sys.stderr)
    client = client or (batch.MockBatchClient(mock_respond) if args.mock else agent.client)
    if pending:
        submit_round(st, agent, client, pending, 1)
    save(st)
    if args.mock:                       # the stand-in service answers at once: finish now
        while collect_once(st, agent, client):
            pass
    return st


def collect_once(st: dict, agent: SupportAgent, client) -> bool:
    """Collect every finished, uncollected batch. Submits a routing round 2 if needed.
    Returns True if something new was submitted (collect again later)."""
    escalate: dict[str, dict] = {}
    for rnd in st["rounds"]:
        if rnd["collected"]:
            continue
        info = batch.status(client, rnd["batch_id"])
        if info["status"] not in batch.FINAL:
            print(f"round {rnd['round']} {rnd['model']}: still {info['status']} "
                  f"({info['completed']}/{info['total']})", file=sys.stderr)
            continue
        got = batch.results(client, rnd["batch_id"], rnd["ids"])
        for qid in rnd["ids"]:
            res = Answer(**st["records"][qid])
            req, r = rnd["requests"][qid], got[qid]
            if rnd["round"] == 1:
                nxt = agent.complete_deferred(res, req, r["body"], r["error"])
                if nxt is not None:
                    escalate[qid] = nxt
            else:
                agent.complete_escalation(res, req, r["body"], r["error"])
            res.cost_is_estimate = st["mock"]
            st["records"][qid] = asdict(res)
        rnd["collected"] = True
        print(f"round {rnd['round']} {rnd['model']}: collected ({info['status']}, "
              f"{info['failed'] or 0} failed)", file=sys.stderr)
    if escalate:
        submit_round(st, agent, client, escalate, max(r["round"] for r in st["rounds"]) + 1)
    save(st)
    if all(r["collected"] for r in st["rounds"]):
        write_output(st)
    return bool(escalate)


def write_output(st: dict) -> None:
    rows, recs = st["rows"], st["records"]
    with open(st["out"], "w", encoding="utf-8") as out:
        for row in rows:
            rec = dict(recs[row["id"]])
            rec.pop("deferred_request", None)
            rec.update({k: row[k] for k in ("id", "category") if k in row})
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
    paid = sum(recs[r["id"]]["cost_usd"] for r in rows)
    std = sum(recs[r["id"]]["cost_usd_standard"] for r in rows)
    errors = sum(bool(recs[r["id"]]["error"]) for r in rows)
    esc = sum(bool(recs[r["id"]]["escalated"]) for r in rows)
    tag = " ESTIMATED (mock)" if st["mock"] else ""
    print(f"\nwrote {st['out']}: {len(rows)} answers, {errors} errors, {esc} escalated\n"
          f"cost ${paid:.4f} at batch prices (${std:.4f} at standard prices){tag}", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=["start", "status", "collect", "cancel"])
    ap.add_argument("--out", required=True, help="results JSONL (state is kept beside it)")
    ap.add_argument("--batch", help="question JSONL (start only)")
    ap.add_argument("--mock", action="store_true", help="stand-in batch service: no key, no cost")
    ap.add_argument("--model", default=None)
    ap.add_argument("--retriever", default=None, choices=["embedding", "keyword", "auto"])
    ap.add_argument("--top-k", type=int, default=None)
    ap.add_argument("--reasoning-effort", default=None)
    ap.add_argument("--verbosity", default=None)
    ap.add_argument("--system-prompt", default=None)
    ap.add_argument("--context-margin", type=lambda v: -1.0 if v.lower() == "off" else float(v),
                    default=None)
    ap.add_argument("--no-faq", action="store_true")
    args = ap.parse_args()

    if args.command == "start":
        if not args.batch:
            ap.error("start needs --batch")
        if state_path(args.out).exists():
            ap.error(f"{state_path(args.out)} exists: a run already uses this --out")
        start(args)
        return 0
    st = load(args.out)
    if st["mock"]:
        print("mock runs finish inside `start`; nothing to do", file=sys.stderr)
        return 0
    agent = build_agent(st["settings"], False)
    if args.command == "status":
        for rnd in st["rounds"]:
            info = batch.status(agent.client, rnd["batch_id"])
            print(f"round {rnd['round']} {rnd['model']} {rnd['batch_id']}: {info['status']} "
                  f"{info['completed']}/{info['total']} done, {info['failed'] or 0} failed"
                  f"{' (collected)' if rnd['collected'] else ''}")
    elif args.command == "cancel":
        for rnd in st["rounds"]:
            if not rnd["collected"]:
                agent.client.batches.cancel(rnd["batch_id"])
                print(f"cancelling {rnd['batch_id']} (finished requests are still returned and billed)")
    else:
        if collect_once(st, agent, agent.client):
            print("routing round submitted: run collect again when status says completed",
                  file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
