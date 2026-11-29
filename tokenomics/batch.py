"""Technique 11: OpenAI's Batch API, half price for work nobody is waiting for.

Send many Chat Completions requests as one file, get the answers within 24 hours, and pay 50%
of the normal price on every token (input, cached input, cache writes, output). Ideal for test
runs and benchmarks; useless for a live chat. Rules (developers.openai.com/api/docs/guides/batch,
read 2026-11-29):

- one JSONL line per request: {"custom_id", "method": "POST", "url": "/v1/chat/completions",
  "body": <the normal request>}; custom_ids unique; ONE model per file;
- at most 50,000 requests and 200 MB per file; completion window "24h" only;
- results come back in any order (match on custom_id); failed requests go to a separate
  error file; at expiry, finished requests are returned (and billed), the rest are errors;
- statuses: validating, failed, in_progress, finalizing, completed, expired, cancelling,
  cancelled.

The request body cannot adapt to a model's quirks after a rejection the way live calls do
(tokenomics/upstream.py), so `chat_body()` builds what GPT-6 models accept: the output cap as
max_completion_tokens, and no temperature.
"""
from __future__ import annotations

import io
import json
from collections.abc import Callable
from pathlib import Path

ENDPOINT = "/v1/chat/completions"
MAX_REQUESTS = 50_000
MAX_BYTES = 200 * 1024 * 1024
FINAL = {"completed", "expired", "cancelled", "failed"}
# Parameters a request may carry into a batch body; anything else (e.g. stream, service_tier)
# is dropped because batch has its own tier and no streaming.
_BODY_KEYS = ("model", "messages", "reasoning_effort", "verbosity", "response_format",
              "tools", "tool_choice", "stop", "seed", "top_p")


def chat_body(request: dict, max_tokens: int) -> dict:
    """A Chat Completions body for a batch line, from an OpenAI-style request."""
    body = {k: request[k] for k in _BODY_KEYS if request.get(k) is not None}
    body["max_completion_tokens"] = max_tokens
    return body


def write_input(path: Path | str, items: list[tuple[str, dict]]) -> int:
    """Write (custom_id, body) pairs as a batch input file. Returns its size in bytes."""
    if not items:
        raise ValueError("a batch needs at least one request")
    if len(items) > MAX_REQUESTS:
        raise ValueError(f"{len(items)} requests: a batch allows at most {MAX_REQUESTS}")
    ids = [cid for cid, _ in items]
    if len(set(ids)) != len(ids):
        raise ValueError("custom_id values must be unique within a batch")
    models = {body.get("model") for _, body in items}
    if len(models) != 1 or None in models:
        raise ValueError(f"a batch file must use exactly one model, got {sorted(map(str, models))}")
    lines = [json.dumps({"custom_id": cid, "method": "POST", "url": ENDPOINT, "body": body},
                        ensure_ascii=False) for cid, body in items]
    data = ("\n".join(lines) + "\n").encode("utf-8")
    if len(data) > MAX_BYTES:
        raise ValueError(f"batch file is {len(data)} bytes: the limit is {MAX_BYTES}")
    Path(path).write_bytes(data)
    return len(data)


def submit(client, path: Path | str, metadata: dict | None = None) -> str:
    """Upload the file and start the batch. Returns the batch id."""
    with open(path, "rb") as fh:
        uploaded = client.files.create(file=fh, purpose="batch")
    batch = client.batches.create(input_file_id=uploaded.id, endpoint=ENDPOINT,
                                  completion_window="24h", metadata=metadata or None)
    return batch.id


def status(client, batch_id: str) -> dict:
    """The batch's state and request counts."""
    b = client.batches.retrieve(batch_id)
    counts = getattr(b, "request_counts", None)
    return {"id": b.id, "status": b.status,
            "total": getattr(counts, "total", None), "completed": getattr(counts, "completed", None),
            "failed": getattr(counts, "failed", None),
            "output_file_id": getattr(b, "output_file_id", None),
            "error_file_id": getattr(b, "error_file_id", None)}


def results(client, batch_id: str, expected_ids: list[str]) -> dict[str, dict]:
    """custom_id -> {"body": response body or None, "error": message or None}, for every
    expected id. Only call once the batch has reached a final status."""
    st = status(client, batch_id)
    if st["status"] not in FINAL:
        raise RuntimeError(f"batch {batch_id} is still {st['status']}")
    out: dict[str, dict] = {}
    for file_id in (st["output_file_id"], st["error_file_id"]):
        if not file_id:
            continue
        for line in client.files.content(file_id).text.splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            resp, err = rec.get("response") or {}, rec.get("error")
            if resp.get("status_code") == 200 and not err:
                out[rec["custom_id"]] = {"body": resp.get("body"), "error": None}
            else:
                msg = (err or {}).get("message") if isinstance(err, dict) else err
                body_err = ((resp.get("body") or {}).get("error") or {}).get("message")
                out[rec["custom_id"]] = {"body": None, "error": msg or body_err
                                         or f"HTTP {resp.get('status_code')}"}
    for cid in expected_ids:
        out.setdefault(cid, {"body": None, "error": f"not in batch results ({st['status']})"})
    return out


class MockBatchClient:
    """Stand-in for the OpenAI client's files/batches calls: no network, no cost. Each batch
    completes at the first status check; `respond(body) -> response body` makes each answer.
    `fail` holds custom_ids to return as errors (to test the error file)."""

    def __init__(self, respond: Callable[[dict], dict], fail: set | None = None):
        self._respond, self._fail = respond, fail or set()
        self._files: dict[str, str] = {}
        self._batches: dict[str, dict] = {}
        self.files, self.batches = _Files(self), _Batches(self)

    def _new_file(self, text: str) -> str:
        fid = f"file-mock-{len(self._files) + 1}"
        self._files[fid] = text
        return fid


class _Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class _Files:
    def __init__(self, c: MockBatchClient):
        self.c = c

    def create(self, file, purpose: str):
        assert purpose == "batch"
        data = file.read()
        return _Obj(id=self.c._new_file(data.decode("utf-8") if isinstance(data, bytes) else data))

    def content(self, file_id: str):
        return _Obj(text=self.c._files[file_id])


class _Batches:
    def __init__(self, c: MockBatchClient):
        self.c = c

    def create(self, input_file_id: str, endpoint: str, completion_window: str, metadata=None):
        assert endpoint == ENDPOINT and completion_window == "24h"
        bid = f"batch-mock-{len(self.c._batches) + 1}"
        self.c._batches[bid] = {"input": input_file_id, "status": "validating"}
        return _Obj(id=bid, status="validating")

    def retrieve(self, batch_id: str):
        b = self.c._batches[batch_id]
        if b["status"] == "validating":                   # finish on the first check
            ok, bad = io.StringIO(), io.StringIO()
            lines = [json.loads(x) for x in self.c._files[b["input"]].splitlines() if x.strip()]
            for i, rec in enumerate(reversed(lines)):     # out of order, like the real API
                if rec["custom_id"] in self.c._fail:
                    err = {"code": "server_error", "message": "mock failure"}
                    bad.write(json.dumps({"id": f"r{i}", "custom_id": rec["custom_id"],
                                          "response": None, "error": err}) + "\n")
                else:
                    ok.write(json.dumps({"id": f"r{i}", "custom_id": rec["custom_id"], "error": None,
                                         "response": {"status_code": 200,
                                                      "body": self.c._respond(rec["body"])}}) + "\n")
            b.update(status="completed", total=len(lines),
                     output=self.c._new_file(ok.getvalue()) if ok.getvalue() else None,
                     errors=self.c._new_file(bad.getvalue()) if bad.getvalue() else None)
        n_bad = len(self.c._files[b["errors"]].splitlines()) if b.get("errors") else 0
        return _Obj(id=batch_id, status=b["status"], output_file_id=b.get("output"),
                    error_file_id=b.get("errors"),
                    request_counts=_Obj(total=b.get("total"), completed=b.get("total", 0) - n_bad,
                                        failed=n_bad))
