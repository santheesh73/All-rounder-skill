"""Headless adapters for coding-agent CLIs used by eval/run_agents.py.

Each adapter knows: where the agent discovers project skills, how to invoke the
skill explicitly, how to run one headless turn (read-only or with edits), and how
to turn its output into a common trace:

  {"tool_calls": [...], "skill_reads": [...], "final_text": str, "result": {...},
   "model": str|None, "timed_out": bool, "wall_seconds": float}

Status:
  claude   model-run verified in this repository (structured stream-json parsing).
  codex, gemini, opencode, copilot   flags checked against each CLI's --help (versions in
           eval/results/hosts-discovery-*.md); model runs need the vendor's API key and have
           not been recorded yet. Their traces use generic parsing: skill reads are paths
           matched anywhere in the JSON event stream, and final_text is the stream's tail.
"""
import datetime as dt
import json
import re
import subprocess
from dataclasses import dataclass

SKILL_PATH = re.compile(r"skills/all-rounder/((?:references/)?(?:playbooks/)?[\w.-]+\.md)")


def _run(cmd, workdir, timeout, env=None):
    started = dt.datetime.now()
    try:
        proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout, env=env)
        out, err, code, timed_out = proc.stdout, proc.stderr, proc.returncode, False
    except subprocess.TimeoutExpired as exc:
        out, err, code, timed_out = (exc.stdout or b"").decode(errors="replace"), "", None, True
    except FileNotFoundError:
        out, err, code, timed_out = "", f"agent CLI not found: {cmd[0]}", 127, False
    return out, err, code, timed_out, round((dt.datetime.now() - started).total_seconds(), 1)


def run_error(code, out, timed_out, err):
    """A run that did not complete normally can never count as a pass."""
    if timed_out:
        return "timed out"
    if code not in (0, None):
        return f"exit {code}: {err.strip()[-200:]}"
    if not out.strip():
        return "no output"
    return None


def generic_trace(out, err, code, timed_out, seconds):
    reads = []
    for match in SKILL_PATH.findall(out):
        if match not in reads:
            reads.append(match)
    return {"tool_calls": [], "skill_reads": reads, "result": None, "model": None,
            "timed_out": timed_out, "wall_seconds": seconds, "final_text": out[-4000:],
            "error": run_error(code, out, timed_out, err)}


@dataclass
class Adapter:
    name: str
    binary: str
    skill_dir: str          # project-relative directory the agent discovers skills from
    explicit_prefix: str    # how a user names the skill in a prompt

    def version(self):
        try:
            return subprocess.run([self.binary, "--version"], capture_output=True, text=True,
                                  timeout=30).stdout.strip().splitlines()[-1]
        except (FileNotFoundError, IndexError, subprocess.TimeoutExpired):
            return "unavailable"

    def command(self, prompt, readonly, model):
        raise NotImplementedError

    def run(self, workdir, prompt, readonly, model, timeout):
        return generic_trace(*_run(self.command(prompt, readonly, model), workdir, timeout))


class Claude(Adapter):
    CODING_TOOLS = "Read,Edit,Write,Glob,Grep,Bash,Skill"
    READONLY_TOOLS = "Read,Glob,Grep,Skill"
    READONLY_DENY = "Bash,Edit,Write,NotebookEdit,WebFetch,WebSearch"

    def command(self, prompt, readonly, model):
        cmd = [self.binary, "-p", prompt, "--output-format", "stream-json", "--verbose",
               "--allowedTools", self.READONLY_TOOLS if readonly else self.CODING_TOOLS,
               "--setting-sources", "project", "--strict-mcp-config",
               "--no-session-persistence", "--max-turns", "60"]
        if readonly:  # --allowedTools only pre-approves; this removes tools
            cmd += ["--disallowedTools", self.READONLY_DENY]
        return cmd + (["--model", model] if model else [])

    def run(self, workdir, prompt, readonly, model, timeout):
        out, err, code, timed_out, seconds = _run(self.command(prompt, readonly, model), workdir, timeout)
        trace = {"tool_calls": [], "skill_reads": [], "result": None, "model": None,
                 "timed_out": timed_out, "wall_seconds": seconds, "final_text": ""}
        for line in out.splitlines():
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
                        trace["skill_reads"] += re.findall(r"[\w/.-]+\.md", command) or ["bash:" + command[:120]]
            if event.get("type") == "result":
                trace["result"] = {k: event.get(k) for k in
                                   ("subtype", "is_error", "num_turns", "duration_ms", "total_cost_usd", "usage")}
                trace["final_text"] = (event.get("result") or "")[-4000:]
        trace["error"] = run_error(code, trace["final_text"], timed_out, err)
        if trace["result"] is None and not trace["error"]:
            trace["error"] = "no result event"
        elif trace["result"] and trace["result"].get("is_error"):
            trace["error"] = "agent reported error: " + trace["final_text"][:200]
        return trace


class Codex(Adapter):
    def command(self, prompt, readonly, model):
        cmd = [self.binary, "exec", "--json", "--skip-git-repo-check",
               "--sandbox", "read-only" if readonly else "workspace-write", prompt]
        return cmd[:2] + (["--model", model] if model else []) + cmd[2:]


class Gemini(Adapter):
    def command(self, prompt, readonly, model):
        cmd = [self.binary, "-p", prompt, "--output-format", "stream-json",
               "--approval-mode", "plan" if readonly else "yolo"]
        return cmd + (["--model", model] if model else [])


class OpenCode(Adapter):
    def command(self, prompt, readonly, model):
        # OpenCode has no read-only flag on `run`; read-only cases rely on the prompt and the
        # disposable workdir, and the scope check still catches edits.
        cmd = [self.binary, "run", "--format", "json", prompt]
        return cmd[:2] + (["--model", model] if model else []) + cmd[2:]


class Copilot(Adapter):
    def command(self, prompt, readonly, model):
        cmd = [self.binary, "-p", prompt, "--output-format", "json"]
        cmd += ["--allow-tool", "read"] if readonly else ["--allow-all-tools"]
        return cmd + (["--model", model] if model else [])


ADAPTERS = {
    "claude": Claude("claude", "claude", ".claude/skills", "/all-rounder "),
    "codex": Codex("codex", "codex", ".agents/skills", "$all-rounder "),
    "gemini": Gemini("gemini", "gemini", ".agents/skills", "Use the all-rounder skill. "),
    "opencode": OpenCode("opencode", "opencode", ".agents/skills", "Use the all-rounder skill. "),
    "copilot": Copilot("copilot", "copilot", ".agents/skills", "Use the all-rounder skill. "),
}
