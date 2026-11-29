#!/usr/bin/env python3
"""Summarize eval records into Markdown tables with pass rates and 95% Wilson intervals.

  python3 eval/summarize.py eval/results/claude-*-v2.3.0.jsonl [--by case|arm]

Runs marked ERROR (the agent did not complete: auth, usage limit, timeout) are counted
separately and excluded from pass rates, so they can never inflate or deflate a result.
Reading records executes nothing, so this needs no sandbox.
"""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path


def wilson(passed, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = passed / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def outcome(record):
    value = record.get("verify") or record.get("verdict")
    return {"PASSED": "PASS", "FAILED": "FAIL"}.get(value, value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--by", choices=["case", "arm"], default="case")
    args = parser.parse_args()
    groups = defaultdict(lambda: defaultdict(list))
    meta = set()
    for path in args.files:
        for line in path.read_text().splitlines():
            r = json.loads(line)
            meta.add((r.get("agent", "claude"), r["fingerprint"][:12], r.get("model") or "?"))
            arm = r.get("arm", "auto")
            key = (r["kind"], r["case"], arm) if args.by == "case" else (r["kind"], arm)
            groups[key]["outcomes"].append(outcome(r))
            cost = (r.get("result") or {}).get("total_cost_usd")
            if cost is not None:
                groups[key]["cost"].append(cost)
            groups[key]["seconds"].append(r.get("wall_seconds") or 0)
    for agent, fp, model in sorted(meta):
        print(f"- agent `{agent}`, model `{model}`, fingerprint `{fp}…`")
    head = "| Kind | Case | Arm |" if args.by == "case" else "| Kind | Arm |"
    print(f"\n{head} Pass | Runs | Rate (95% CI) | Errors | Mean cost | Mean s |")
    print("|" + " --- |" * (head.count("|") - 1 + 6))
    for key in sorted(groups):
        g = groups[key]
        valid = [o for o in g["outcomes"] if o in ("PASS", "FAIL", "UNAVAILABLE")]
        passed = sum(o == "PASS" for o in valid)
        errors = sum(o == "ERROR" for o in g["outcomes"])
        lo, hi = wilson(passed, len(valid))
        rate = f"{passed / len(valid):.0%} ({lo:.0%}–{hi:.0%})" if valid else "—"
        cost = f"${sum(g['cost']) / len(g['cost']):.3f}" if g["cost"] else "—"
        secs = f"{sum(g['seconds']) / len(g['seconds']):.1f}"
        print("| " + " | ".join(key) + f" | {passed} | {len(valid)} | {rate} | {errors} | {cost} | {secs} |")


if __name__ == "__main__":
    main()
