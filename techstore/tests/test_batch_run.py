"""Technique 11 in TechStore: batch runs (mock batch service) and Flex pricing. No API calls."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import agent as agent_mod  # noqa: E402
import batch_run  # noqa: E402
import config  # noqa: E402
from tokenomics import batch  # noqa: E402


def _args(tmp_path, questions, **kw):
    qfile = tmp_path / "q.jsonl"
    qfile.write_text("".join(json.dumps(q) + "\n" for q in questions))
    base = dict(batch=str(qfile), out=str(tmp_path / "out.jsonl"), mock=True, model=None,
                retriever="keyword", top_k=None, reasoning_effort=None, verbosity=None,
                system_prompt=None, context_margin=None, no_faq=True)
    base.update(kw)
    return SimpleNamespace(**base)


QUESTIONS = [{"id": "q1", "category": "simple_faq", "question": "Is delivery free?"},
             {"id": "q2", "category": "simple_faq", "question": "How long do I have to return something?"}]


def test_batch_run_half_price_and_same_output_format(tmp_path):
    st = batch_run.start(_args(tmp_path, QUESTIONS, model=config.FRONTIER_MODEL))
    rows = [json.loads(line) for line in open(st["out"])]
    assert [r["id"] for r in rows] == ["q1", "q2"] and all("deferred_request" not in r for r in rows)
    for r in rows:
        assert r["service_tier"] == "batch" and r["cost_is_estimate"] and not r["error"]
        assert abs(r["cost_usd"] - r["cost_usd_standard"] / 2) < 2e-6
        assert r["answer"].startswith("[MOCK BATCH RESPONSE")


def test_batch_routing_escalates_in_a_second_round(tmp_path):
    def respond(body):                     # Luna hedges on q2, Sol answers cleanly
        text = ("I'm not sure, I think it might be 30 days." if body["model"] == config.ECONOMY_MODEL
                and "return" in body["messages"][-1]["content"] else "Clear answer.")
        return {"choices": [{"message": {"content": text}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 600, "completion_tokens": 40}}
    st = batch_run.start(_args(tmp_path, QUESTIONS, model="auto"), client=batch.MockBatchClient(respond))
    rows = {r["id"]: r for r in map(json.loads, open(st["out"]))}
    assert [r["round"] for r in st["rounds"]] == [1, 2] and st["rounds"][1]["ids"] == ["q2"]
    assert not rows["q1"]["escalated"] and rows["q1"]["model"] == config.ECONOMY_MODEL
    q2 = rows["q2"]
    assert q2["escalated"] and q2["model"] == config.FRONTIER_MODEL and q2["answer"] == "Clear answer."
    expected = (config.price(config.ECONOMY_MODEL, 600, 40, tier="batch")
                + config.price(config.FRONTIER_MODEL, 600, 40, tier="batch"))
    assert abs(q2["cost_usd"] - expected) < 2e-6 and q2["prompt_tokens"] == 1200


def test_flex_requests_are_sent_and_billed_at_half_price(monkeypatch):
    sent = {}

    def fake_call(self, request, result):
        sent.update(request)
        result.answer, result.finish_reason = "ok", "stop"
        result.prompt_tokens, result.completion_tokens = 600, 40
        tier = request.get("service_tier") or "standard"
        result.service_tier = tier
        result.cost_usd = round(config.price(request["model"], 600, 40, tier=tier), 6)
        result.cost_usd_standard = round(config.price(request["model"], 600, 40), 6)
    monkeypatch.setattr(agent_mod.SupportAgent, "_call_model", fake_call)
    a = agent_mod.SupportAgent(retriever_mode="keyword", faq=False, service_tier="flex", limits=False)
    res = a.ask("Is delivery free?")
    assert sent["service_tier"] == "flex" and res.service_tier == "flex"
    assert abs(res.cost_usd - res.cost_usd_standard / 2) < 2e-6
