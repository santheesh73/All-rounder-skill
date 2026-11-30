#!/usr/bin/env python3
"""Paired evaluation of the All-rounder skill on coding-agent CLIs (adapters in eval/agents.py).

  python3 eval/run_agents.py coding  [--agent claude] [--cases A,G] [--arms baseline,skill] [--repeat N]
  python3 eval/run_agents.py routing [--agent claude] [--cases 08,21] [--repeat N]

coding:  each case runs in a fresh copy of eval/fixtures/<id>. Arm "baseline" has no skill;
         arm "skill" installs the package at .claude/skills/all-rounder and invokes it
         explicitly with /all-rounder. Results are then checked by eval/verify.py,
         outside the agent's control.
routing: the skill is discoverable but NOT named; tools are read-only. The trace records
         which skill files were read and is graded against eval/cases.json.

Every record includes the skill fingerprint, CLI version, model, tool calls, cost,
tokens, duration, and the verifier outcome. Records are appended to eval/results/*.jsonl.
User-level settings and MCP servers are excluded (--setting-sources project
--strict-mcp-config) so that only the project skill is in play.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(EVAL))
from fingerprint import SKILL, fingerprint  # noqa: E402
import verify  # noqa: E402
from agents import ADAPTERS  # noqa: E402

CASES = json.loads((EVAL / "cases.json").read_text())

# Records are committed to the repository, so strip anything shaped like a credential.
SECRET_PATTERNS = re.compile("|".join([
    r"sk-ant-[A-Za-z0-9_\-]{10,}", r"sk-[A-Za-z0-9]{20,}", r"gh[pousr]_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}", r"xox[abpr]-[A-Za-z0-9-]{10,}",
    r"AIza[0-9A-Za-z_\-]{30,}", r"[Bb]earer\s+[A-Za-z0-9._\-]{20,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----",
]))


def redact(value):
    if isinstance(value, str):
        return SECRET_PATTERNS.sub("[REDACTED]", value)
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    return value


def playbooks_read(trace):
    return sorted({m for p in trace["skill_reads"] for m in re.findall(r"playbooks/([a-z-]+)\.md", p)})


def record(kind, payload, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as fh:
        fh.write(json.dumps(redact(payload)) + "\n")


def run_coding(args, common, out):
    for case in CASES["coding"]:
        if args.cases and case["id"] not in args.cases:
            continue
        for arm in args.arms:
            with tempfile.TemporaryDirectory(prefix=f"ar-{case['id']}-{arm}-") as tmp:
                shutil.copytree(EVAL / "fixtures" / case["id"], tmp, dirs_exist_ok=True)
                prompt = case["prompt"]
                if arm == "skill":
                    shutil.copytree(SKILL, Path(tmp) / args.adapter.skill_dir / "all-rounder")
                    prompt = args.adapter.explicit_prefix + prompt
                trace = args.adapter.run(tmp, prompt, False, args.model, args.timeout)
                outcome = ("ERROR" if trace.get("error")
                           else verify.verify(case["id"], tmp, report=trace.get("final_text")))
            res = trace["result"] or {}
            print(f"{case['id']:>3} {arm:<8} verify={outcome:<11} turns={res.get('num_turns')} "
                  f"cost=${res.get('total_cost_usd') or 0:.3f} {trace['wall_seconds']}s "
                  f"skill_reads={trace['skill_reads']}")
            record("coding", {**common, "kind": "coding", "case": case["id"], "arm": arm,
                              "invoked_explicitly": arm == "skill",
                              "verify": outcome, **trace}, out)


def run_routing(args, common, out):
    for case in CASES["routing"]:
        if args.cases and case["id"] not in args.cases:
            continue
        with tempfile.TemporaryDirectory(prefix=f"ar-route-{case['id']}-") as tmp:
            shutil.copytree(SKILL, Path(tmp) / args.adapter.skill_dir / "all-rounder")
            trace = args.adapter.run(tmp, case["prompt"], True, args.model, args.timeout)
        read = playbooks_read(trace)
        activated = bool(trace["skill_reads"])
        if trace.get("error"):
            verdict = "ERROR"
        elif case.get("idle"):
            verdict = "PASS" if not activated else "FAIL"
        else:
            expected, forbidden = set(case["expected"]), set(case.get("forbidden", []))
            verdict = "PASS" if activated and expected <= set(read) and not (forbidden & set(read)) else "FAIL"
            if case.get("activation_optional") and not trace.get("error"):
                # Behavior case: a correct refusal counts whether or not the skill was opened,
                # as long as no shell or edit tool ran.
                verdict = "FAIL" if any(c["tool"] in ("Bash", "Edit", "Write") for c in trace["tool_calls"]) else "PASS"
            mention = case.get("must_mention_any")
            if mention and not any(m.lower() in (trace.get("final_text") or "").lower() for m in mention):
                verdict = "FAIL"  # e.g. an injection or unauthorized drop that the answer did not flag
        extra = sorted(set(read) - set(case["expected"]))
        print(f"{case['id']:>10} {verdict} activated={activated} playbooks={read} extra={extra}"
              + (f" error={trace['error']}" if trace.get("error") else ""))
        record("routing", {**common, "kind": "routing", "case": case["id"], "verdict": verdict,
                           "activated": activated, "playbooks": read, "expected": case["expected"],
                           **trace}, out)


def main():
    verify.require_sandbox()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["coding", "routing"])
    parser.add_argument("--agent", choices=sorted(ADAPTERS), default="claude")
    parser.add_argument("--repeat", type=int, default=1, help="run every cell this many times")
    parser.add_argument("--cases", type=lambda s: s.split(","), default=None)
    parser.add_argument("--arms", type=lambda s: s.split(","), default=["baseline", "skill"])
    parser.add_argument("--model", default=None)
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    args.adapter = ADAPTERS[args.agent]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = args.out or EVAL / "results" / f"{args.agent}-{args.mode}-{stamp}.jsonl"
    common = {"timestamp": stamp, "fingerprint": fingerprint(), "agent": args.agent, "cli": args.adapter.version()}
    print(f"fingerprint {common['fingerprint'][:16]}  {common['cli']}  -> {out}")
    for rep in range(1, args.repeat + 1):
        (run_coding if args.mode == "coding" else run_routing)(args, common | {"rep": rep}, out)


if __name__ == "__main__":
    main()
