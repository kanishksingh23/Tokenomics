"""Technique 11: Batch API helpers and price tiers. No network, no cost."""
from __future__ import annotations

import json

import pytest

from tokenomics import batch
from tokenomics.pricing import price, tier_factor, usage_numbers


def _answer(body):
    return {"choices": [{"message": {"content": f"answer to {body['messages'][-1]['content']}"},
                         "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10}}


def _body(q, model="gpt-6-luna"):
    return {"model": model, "messages": [{"role": "user", "content": q}], "max_completion_tokens": 50}


def test_price_tiers_are_half_price_and_unknown_tiers_refused():
    full = price("gpt-6.1-sol", 1000, 100, cached_prompt_tokens=200, cache_write_tokens=300)
    assert price("gpt-6.1-sol", 1000, 100, 200, 300, tier="batch") == pytest.approx(full / 2)
    assert price("gpt-6.1-sol", 1000, 100, 200, 300, tier="flex") == pytest.approx(full / 2)
    assert price("gpt-6.1-sol", 1000, 100, 200, 300, tier="default") == pytest.approx(full)
    with pytest.raises(ValueError):
        tier_factor("priority")                       # costs MORE: never billed as standard
    assert usage_numbers({"prompt_tokens": 9, "completion_tokens": 3,
                          "prompt_tokens_details": {"cached_tokens": 4}}) == (9, 3, 4, 0, 0)


def test_chat_body_fits_gpt6_rules():
    body = batch.chat_body({"model": "m", "messages": [], "temperature": 0, "stream": True,
                            "service_tier": "flex", "verbosity": "low", "reasoning_effort": None}, 2000)
    assert body == {"model": "m", "messages": [], "verbosity": "low", "max_completion_tokens": 2000}


def test_input_file_rules(tmp_path):
    p = tmp_path / "in.jsonl"
    batch.write_input(p, [("a", _body("x")), ("b", _body("y"))])
    first = json.loads(p.read_text().splitlines()[0])
    assert first["custom_id"] == "a" and first["method"] == "POST" and first["url"] == batch.ENDPOINT
    with pytest.raises(ValueError, match="one model"):
        batch.write_input(p, [("a", _body("x")), ("b", _body("y", model="gpt-6.1-sol"))])
    with pytest.raises(ValueError, match="unique"):
        batch.write_input(p, [("a", _body("x")), ("a", _body("y"))])
    with pytest.raises(ValueError, match="at least one"):
        batch.write_input(p, [])


def test_submit_and_results_match_by_id_with_errors_and_missing(tmp_path):
    client = batch.MockBatchClient(_answer, fail={"b"})
    p = tmp_path / "in.jsonl"
    batch.write_input(p, [("a", _body("first")), ("b", _body("second")), ("c", _body("third"))])
    bid = batch.submit(client, p)
    st = batch.status(client, bid)
    assert st["status"] == "completed" and st["total"] == 3 and st["failed"] == 1
    got = batch.results(client, bid, ["a", "b", "c", "zzz"])
    assert got["a"]["body"]["choices"][0]["message"]["content"] == "answer to first"   # by id, not order
    assert got["c"]["error"] is None
    assert got["b"]["body"] is None and "mock failure" in got["b"]["error"]
    assert "not in batch results" in got["zzz"]["error"]


def test_results_refuse_unfinished_batches():
    class Pending:
        class batches:
            @staticmethod
            def retrieve(bid):
                return type("B", (), {"id": bid, "status": "in_progress", "request_counts": None})()
    with pytest.raises(RuntimeError, match="in_progress"):
        batch.results(Pending, "b1", ["a"])


def test_price_table_age_warns_then_fails():
    from datetime import date, timedelta

    from tokenomics import pricing
    checked = date.fromisoformat(pricing.PRICING_AS_OF)
    assert pricing.pricing_age_days(checked + timedelta(days=10)) == 10
    assert pricing.pricing_status(checked + timedelta(days=pricing.WARN_AFTER_DAYS))[0] == "ok"
    assert pricing.pricing_status(checked + timedelta(days=pricing.WARN_AFTER_DAYS + 1))[0] == "warn"
    assert pricing.pricing_status(checked + timedelta(days=pricing.STALE_AFTER_DAYS))[0] == "warn"
    level, msg = pricing.pricing_status(checked + timedelta(days=pricing.STALE_AFTER_DAYS + 1))
    assert level == "stale" and "pricing page" in msg
    assert pricing.pricing_status(checked - timedelta(days=1))[0] == "invalid"   # typo'd future date
