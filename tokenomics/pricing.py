"""Model prices and the cost of one call.

$ per 1M tokens, Standard tier, short context (<= 272K input tokens). First verified 2026-10-03,
re-checked 2026-11-30 against developers.openai.com/api/docs/pricing: unchanged (the "cache_write"
column is the page's "30m write"; a 12-hour cache write, 2x input, is not used). Model ids verified
on the account's Limits page.

Batch and Flex tiers (read 2026-11-29): exactly 50% of every column, including cached input
and cache writes, for both GPT-6 models we use. Batch = requests sent in bulk, answered within
24 hours; Flex = a normal request with service_tier="flex", slower and sometimes refused
(refusals are not charged). `price(..., tier=...)` applies the factor.

Prompt caching (developers.openai.com/api/docs/guides/prompt-caching, read 2026-11-18):
prompts of 1,024+ tokens can be cached by exact prefix; writing a prefix costs 1.25x input
(30-minute cache), reading it 0.05x for GPT-6.1 Sol and 0.1x for others. Confirmed with real
calls 2026-11-25: Chat Completions reports both cached and written tokens; price() bills both.

Staleness: these prices are typed in by hand, so they go out of date silently. Every cost in
the project depends on them. `python -m tokenomics.pricing` reports the table's age: a warning
from WARN_AFTER_DAYS, a failure (exit 1) after STALE_AFTER_DAYS. CI runs it on every push and
weekly. To clear it, re-check every row on the pricing page, then move PRICING_AS_OF.
"""
from __future__ import annotations

import os
import sys
from datetime import date

PRICING = {
    "gpt-6.1-sol": {"input": 2.00,  "cached_input": 0.10, "cache_write": 2.50,  "output": 10.00},
    "gpt-6-luna":  {"input": 0.10,  "cached_input": 0.01, "cache_write": 0.125, "output": 0.50},
    "gpt-6-astra": {"input": 10.00, "cached_input": 1.00, "cache_write": 12.50, "output": 50.00},
}
PRICING_AS_OF = "2026-11-30"
WARN_AFTER_DAYS = 60     # heads-up: re-check soon (and always before a final run)
STALE_AFTER_DAYS = 90    # the design's limit (Tokenomics.md): CI fails beyond this

# Price factor per service tier. "default" is what OpenAI reports for Standard. Anything else
# (e.g. a priority tier, which costs MORE) is refused rather than silently billed as Standard.
TIER_FACTOR = {"standard": 1.0, "default": 1.0, "batch": 0.5, "flex": 0.5}


def tier_factor(tier: str | None) -> float:
    if tier is None:
        return 1.0
    if tier not in TIER_FACTOR:
        raise ValueError(f"unknown service tier {tier!r}: add its price factor to TIER_FACTOR")
    return TIER_FACTOR[tier]


def price(model: str, prompt_tokens: int, completion_tokens: int,
          cached_prompt_tokens: int = 0, cache_write_tokens: int = 0,
          tier: str | None = None) -> float:
    """USD cost of one call. Unknown models cost 0 and are flagged by the caller.

    `prompt_tokens` is the provider's total, which includes cached and newly written
    tokens: cached ones are billed at the cheap read rate, written ones at the write rate
    (1.25x), the rest at the normal input rate. `tier`: None/"standard"/"default", or
    "batch"/"flex" (half price).
    """
    p = PRICING.get(model)
    if not p:
        return 0.0
    cached = min(max(cached_prompt_tokens, 0), prompt_tokens)
    written = min(max(cache_write_tokens, 0), prompt_tokens - cached)
    return tier_factor(tier) * ((prompt_tokens - cached - written) * p["input"]
                                + cached * p.get("cached_input", p["input"])
                                + written * p.get("cache_write", p["input"])
                                + completion_tokens * p["output"]) / 1e6


def usage_numbers(usage: dict | None) -> tuple[int, int, int, int, int]:
    """prompt, completion, cached, cache-written, reasoning tokens from either API's usage
    (Chat Completions: prompt_/completion_tokens_details; Responses: input_/output_...)."""
    usage = usage or {}
    details = usage.get("prompt_tokens_details") or usage.get("input_tokens_details") or {}
    out = usage.get("completion_tokens_details") or usage.get("output_tokens_details") or {}
    return (usage.get("prompt_tokens") or usage.get("input_tokens") or 0,
            usage.get("completion_tokens") or usage.get("output_tokens") or 0,
            details.get("cached_tokens") or 0, details.get("cache_write_tokens") or 0,
            out.get("reasoning_tokens") or 0)


def pricing_age_days(today: date | None = None) -> int:
    """Days since the price table was last checked against the provider's pricing page."""
    return ((today or date.today()) - date.fromisoformat(PRICING_AS_OF)).days


def pricing_status(today: date | None = None) -> tuple[str, str]:
    """("ok" | "warn" | "stale" | "invalid", message) for the price table's age."""
    age = pricing_age_days(today)
    if age < 0:
        return "invalid", f"PRICING_AS_OF {PRICING_AS_OF} is in the future: fix the date"
    msg = f"price table is {age} days old (checked {PRICING_AS_OF})"
    if age > STALE_AFTER_DAYS:
        return "stale", (f"{msg}: over the {STALE_AFTER_DAYS}-day limit. Re-check every price on "
                         "the provider's pricing page, then update PRICING and PRICING_AS_OF")
    if age > WARN_AFTER_DAYS:
        return "warn", (f"{msg}: re-check it on the provider's pricing page soon "
                        f"(CI fails after {STALE_AFTER_DAYS} days)")
    return "ok", msg


def main() -> int:
    """`python -m tokenomics.pricing`: print the table's age. Exit 1 if stale or invalid.
    On GitHub Actions, warnings and failures also show as annotations on the run page."""
    level, msg = pricing_status()
    print(msg)
    if os.environ.get("GITHUB_ACTIONS") == "true" and level != "ok":
        kind = "warning" if level == "warn" else "error"
        print(f"::{kind} file=tokenomics/pricing.py,title=Price table age::{msg}")
    return 1 if level in ("stale", "invalid") else 0


if __name__ == "__main__":
    sys.exit(main())
