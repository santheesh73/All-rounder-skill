#!/usr/bin/env python3
"""Static validation for the All-rounder skill package.

Checks the Agent Skills frontmatter, package portability, playbook structure,
routing coverage, internal Markdown links and anchors, and the Claude Code mirror.
Run from anywhere: python3 scripts/validate_skill.py
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".agents" / "skills" / "all-rounder"
PLAYBOOKS = SKILL / "references" / "playbooks"
MIRROR = ROOT / ".claude" / "skills" / "all-rounder"
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
SECTIONS = ["Purpose", "Activation conditions", "Required context", "Execution procedure",
            "Decision criteria", "Quality and safety rules", "Failure handling",
            "Expected result", "Completion criteria", "Worked example"]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")

errors = []

# Context budgets (words). The entrypoint is always loaded; playbooks and references load on
# demand. These limits keep the skill cheap as it grows; raise them only deliberately.
BUDGET = {"entrypoint": 1800, "playbook": 800, "reference": 1000, "package": 16000, "typical_load": 4200}

HIDDEN_CHARS = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff]")
SECRETS = re.compile("|".join([
    r"sk-ant-[A-Za-z0-9_\-]{10,}", r"\bsk-[A-Za-z0-9]{32,}", r"gh[pousr]_[A-Za-z0-9]{30,}",
    r"github_pat_[A-Za-z0-9_]{30,}", r"\bAKIA[0-9A-Z]{16}\b", r"xox[abpr]-[0-9A-Za-z-]{10,}",
    r"AIza[0-9A-Za-z_\-]{35}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
]))
PIPE_TO_SHELL = re.compile(r"(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(ba|z)?sh\b")
# External hosts the skill package may link to. Add hosts deliberately, in review.
LINK_HOSTS = {"asvs.owasp.org", "owasp.org", "semver.org"}
TEXT_SUFFIXES = {".md", ".py", ".sh", ".mjs", ".js", ".json", ".yml", ".yaml", ".sql", ".html", ".txt", ".toml", ""}


def fail(message):
    errors.append(message)


def slug(heading):
    text = re.sub(r"[`*_]", "", heading.strip().lower())
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def anchors(path):
    found = set()
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_code = not in_code
        elif not in_code and line.startswith("#"):
            found.add(slug(line.lstrip("#")))
    return found


def strip_code(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)


def check_frontmatter():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return fail("SKILL.md: missing YAML frontmatter")
    meta = yaml.safe_load(match.group(1))
    unknown = set(meta) - ALLOWED_KEYS
    if unknown:
        fail(f"SKILL.md: unknown frontmatter keys {sorted(unknown)}")
    name = meta.get("name", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        fail(f"SKILL.md: invalid name {name!r}")
    if name != SKILL.name:
        fail(f"SKILL.md: name {name!r} must match directory {SKILL.name!r}")
    description = meta.get("description", "")
    if not description or len(description) > 1024:
        fail(f"SKILL.md: description must be 1-1024 chars (got {len(description)})")
    if "Do not use" not in description:
        fail("SKILL.md: description should state when not to use the skill")
    if len(meta.get("compatibility", "")) > 500:
        fail("SKILL.md: compatibility exceeds 500 chars")
    metadata = meta.get("metadata", {})
    if not isinstance(metadata, dict) or not all(isinstance(v, str) for v in metadata.values()):
        fail("SKILL.md: metadata must map strings to strings")
    version = metadata.get("version", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        fail(f"SKILL.md: metadata.version must be semver (got {version!r})")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    if f"## [{version}]" not in changelog:
        fail(f"CHANGELOG.md: no entry for version {version}")
    lines = text.count("\n")
    if lines > 500:
        fail(f"SKILL.md: {lines} lines; keep the entrypoint under 500")
    return lines


def check_playbooks():
    skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    names = sorted(p.stem for p in PLAYBOOKS.glob("*.md"))
    for path in PLAYBOOKS.glob("*.md"):
        headings = [h[3:].strip() for h in strip_code(path.read_text(encoding="utf-8")).splitlines()
                    if h.startswith("## ")]
        if headings != SECTIONS:
            fail(f"{path.relative_to(ROOT)}: sections {headings} != required {SECTIONS}")
        if f"references/playbooks/{path.name}" not in skill_text:
            fail(f"SKILL.md: routing table does not link {path.name}")
    cases = json.loads((ROOT / "eval" / "cases.json").read_text())
    covered = set()
    for case in cases["routing"]:
        covered |= set(case.get("expected", []))
        for expected in case.get("expected", []) + case.get("forbidden", []):
            if expected not in names:
                fail(f"eval/cases.json: case {case['id']} names unknown playbook {expected}")
    for name in sorted(set(names) - covered):
        fail(f"eval/cases.json: playbook {name} has no routing case (add one before adding a playbook)")
    if not any(case.get("idle") for case in cases["routing"]):
        fail("eval/cases.json: keep at least one idle (non-engineering) routing case")
    return names


def words(path):
    return len(path.read_text(encoding="utf-8").split())


def check_budgets():
    sizes = {}
    entry = words(SKILL / "SKILL.md")
    if entry > BUDGET["entrypoint"]:
        fail(f"SKILL.md: {entry} words exceeds entrypoint budget {BUDGET['entrypoint']}")
    for path in sorted(PLAYBOOKS.glob("*.md")):
        sizes[path.stem] = words(path)
        if sizes[path.stem] > BUDGET["playbook"]:
            fail(f"{path.relative_to(ROOT)}: {sizes[path.stem]} words exceeds playbook budget {BUDGET['playbook']}")
    refs = {p.stem: words(p) for p in (SKILL / "references").glob("*.md")}
    for name, count in refs.items():
        if count > BUDGET["reference"]:
            fail(f"references/{name}.md: {count} words exceeds reference budget {BUDGET['reference']}")
    total = entry + sum(sizes.values()) + sum(refs.values())
    if total > BUDGET["package"]:
        fail(f"package: {total} words exceeds budget {BUDGET['package']}")
    # Worst realistic load: entrypoint + two largest playbooks + risk policy + quality gates.
    typical = entry + sum(sorted(sizes.values())[-2:]) + refs.get("risk-policy", 0) + refs.get("quality-gates", 0)
    if typical > BUDGET["typical_load"]:
        fail(f"typical load {typical} words exceeds budget {BUDGET['typical_load']}")
    return entry, total, typical


def check_links():
    count = 0
    for path in sorted(ROOT.rglob("*.md")):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in {".git", "node_modules"} or rel.parts[:1] == (".claude",):
            continue
        for target in LINK.findall(strip_code(path.read_text(encoding="utf-8"))):
            if re.match(r"[a-z]+:", target):
                continue
            count += 1
            file_part, _, anchor = target.partition("#")
            dest = (path.parent / file_part).resolve() if file_part else path
            if not dest.exists():
                fail(f"{rel}: broken link {target}")
                continue
            if SKILL in path.parents and SKILL not in dest.parents and dest != SKILL:
                fail(f"{rel}: skill file links outside the package ({target}); it will break when copied")
            if anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                fail(f"{rel}: missing anchor #{anchor} in {dest.relative_to(ROOT)}")
    return count


def check_mirror():
    if not MIRROR.exists():
        return fail(".claude/skills/all-rounder is missing (Claude Code discovery path)")
    if MIRROR.resolve() != SKILL.resolve():
        fail(".claude/skills/all-rounder must be a symlink to .agents/skills/all-rounder")


def check_package_contents():
    for path in SKILL.rglob("*"):
        if path.is_file() and path.suffix != ".md":
            fail(f"{path.relative_to(ROOT)}: package should contain Markdown only")
    text = " ".join(p.read_text(encoding="utf-8") for p in SKILL.rglob("*.md"))
    for leaked in ("gpt-", "validation-scenarios", "eval/"):
        if leaked in text:
            fail(f"skill package references evaluation material ({leaked!r})")


def repo_text_files():
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in {".git", "node_modules"} or "node_modules" in rel.parts or not path.is_file():
            continue
        if path.is_symlink() or path.suffix not in TEXT_SUFFIXES:
            continue
        yield rel, path.read_text(encoding="utf-8", errors="replace")


def check_security():
    """Repository and package rules that keep the skill safe to install."""
    for rel, text in repo_text_files():
        if HIDDEN_CHARS.search(text):
            fail(f"{rel}: contains zero-width or bidirectional control characters")
        if SECRETS.search(text):
            fail(f"{rel}: contains a credential-shaped string")
    for path in SKILL.rglob("*"):
        rel = path.relative_to(ROOT)
        if path.is_symlink():
            fail(f"{rel}: symlinks are not allowed inside the package")
        if path.is_file() and path.stat().st_mode & 0o111:
            fail(f"{rel}: executable bit set inside the package")
        if path.suffix != ".md" or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if "<!--" in text:
            fail(f"{rel}: HTML comments can hide instructions from reviewers; remove them")
        if PIPE_TO_SHELL.search(text):
            fail(f"{rel}: pipes a download into a shell")
        for target in LINK.findall(text):
            if re.match(r"[a-z]+:", target):
                host = re.match(r"https://([^/]+)", target)
                if not host or host.group(1) not in LINK_HOSTS:
                    fail(f"{rel}: external link {target} is not https on an allowlisted host")
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        rel = wf.relative_to(ROOT)
        doc = yaml.safe_load(wf.read_text())
        triggers = doc.get(True, doc.get("on", {}))  # YAML 1.1 parses `on:` as True
        if "pull_request_target" in (triggers or {}):
            fail(f"{rel}: pull_request_target runs untrusted code with secrets; not allowed")
        if doc.get("permissions") is None:
            fail(f"{rel}: set top-level least-privilege permissions")
        for job_name, job in doc.get("jobs", {}).items():
            for step in job.get("steps", []):
                uses = step.get("uses")
                if uses and not re.fullmatch(r"[\w.-]+/[\w./-]+@[0-9a-f]{40}", uses):
                    fail(f"{rel}: job {job_name} uses unpinned action {uses} (pin a full commit SHA)")
                if uses and uses.startswith("actions/checkout@") and \
                        (step.get("with") or {}).get("persist-credentials") is not False:
                    fail(f"{rel}: job {job_name} checkout must set persist-credentials: false")


if __name__ == "__main__":
    lines = check_frontmatter()
    names = check_playbooks()
    links = check_links()
    check_mirror()
    check_package_contents()
    check_security()
    entry_words, total_words, typical_words = check_budgets()
    if errors:
        print("\n".join(f"FAIL {e}" for e in errors))
        sys.exit(1)
    print(f"OK: frontmatter, {len(names)} playbooks (all routing-covered), {links} internal links, mirror, "
          f"security rules; words: entrypoint {entry_words}, typical load {typical_words}, package {total_words}")
