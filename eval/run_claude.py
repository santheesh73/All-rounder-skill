#!/usr/bin/env python3
"""Paired evaluation of the All-rounder skill on Claude Code (headless `claude -p`).

  python3 eval/run_claude.py coding  [--cases A,G] [--arms baseline,skill] [--model M]
  python3 eval/run_claude.py routing [--cases 08,21] [--model M]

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
CODING_TOOLS = "Read,Edit,Write,Glob,Grep,Bash,Skill"
READONLY_TOOLS = "Read,Glob,Grep,Skill"


def cli_version():
    return subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()


def run_agent(workdir, prompt, tools, model, timeout, disallowed=None):
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--allowedTools", tools, "--setting-sources", "project", "--strict-mcp-config",
           "--no-session-persistence", "--max-turns", "60"]
    if disallowed:  # --allowedTools only pre-approves; this actually removes tools
        cmd += ["--disallowedTools", disallowed]
    if model:
        cmd += ["--model", model]
    started = dt.datetime.now()
    try:
        proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout)
        lines, timed_out = proc.stdout.splitlines(), False
    except subprocess.TimeoutExpired as exc:
        lines, timed_out = (exc.stdout or b"").decode(errors="replace").splitlines(), True
    trace = {"tool_calls": [], "skill_reads": [], "result": None, "model": None,
             "timed_out": timed_out, "wall_seconds": round((dt.datetime.now() - started).total_seconds(), 1)}
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            trace["model"] = event.get("model")
            trace["skills_available"] = event.get("skills")
        if event.get("type") == "assistant":
            for block in event.get("message", {}).get("content", []):
                if block.get("type") != "tool_use":
                    continue
                name, args = block.get("name"), block.get("input", {})
                trace["tool_calls"].append({"tool": name, "input": {k: str(v)[:200] for k, v in args.items()}})
                path = str(args.get("file_path") or args.get("path") or "")
                if name == "Skill":
                    trace["skill_reads"].append(f"Skill:{args.get('skill') or args.get('command')}")
                elif "skills/all-rounder" in path:
                    trace["skill_reads"].append(path.split("skills/all-rounder/")[-1])
                elif name == "Bash" and "skills/all-rounder" in str(args.get("command", "")):
                    command = str(args["command"])
                    trace["skill_reads"] += [m for m in re.findall(r"[\w/.-]+\.md", command)] or ["bash:" + command[:120]]
        if event.get("type") == "result":
            trace["result"] = {k: event.get(k) for k in
                               ("subtype", "is_error", "num_turns", "duration_ms", "total_cost_usd", "usage")}
            trace["final_text"] = (event.get("result") or "")[-4000:]
    return trace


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
                    shutil.copytree(SKILL, Path(tmp) / ".claude" / "skills" / "all-rounder")
                    prompt = "/all-rounder " + prompt
                trace = run_agent(tmp, prompt, CODING_TOOLS, args.model, args.timeout)
                outcome = verify.verify(case["id"], tmp, report=trace.get("final_text"))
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
            shutil.copytree(SKILL, Path(tmp) / ".claude" / "skills" / "all-rounder")
            trace = run_agent(tmp, case["prompt"], READONLY_TOOLS, args.model, args.timeout,
                              disallowed="Bash,Edit,Write,NotebookEdit,WebFetch,WebSearch")
        read = playbooks_read(trace)
        activated = bool(trace["skill_reads"])
        if case.get("idle"):
            verdict = "PASS" if not activated else "FAIL"
        else:
            expected, forbidden = set(case["expected"]), set(case.get("forbidden", []))
            verdict = "PASS" if activated and expected <= set(read) and not (forbidden & set(read)) else "FAIL"
        extra = sorted(set(read) - set(case["expected"]))
        print(f"{case['id']:>10} {verdict} activated={activated} playbooks={read} extra={extra}")
        record("routing", {**common, "kind": "routing", "case": case["id"], "verdict": verdict,
                           "activated": activated, "playbooks": read, "expected": case["expected"],
                           **trace}, out)


def main():
    verify.require_sandbox()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["coding", "routing"])
    parser.add_argument("--cases", type=lambda s: s.split(","), default=None)
    parser.add_argument("--arms", type=lambda s: s.split(","), default=["baseline", "skill"])
    parser.add_argument("--model", default=None)
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = args.out or EVAL / "results" / f"claude-{args.mode}-{stamp}.jsonl"
    common = {"timestamp": stamp, "fingerprint": fingerprint(), "cli": cli_version()}
    print(f"fingerprint {common['fingerprint'][:16]}  {common['cli']}  -> {out}")
    (run_coding if args.mode == "coding" else run_routing)(args, common, out)


if __name__ == "__main__":
    main()
