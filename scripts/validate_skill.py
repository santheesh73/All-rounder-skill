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
    for case in cases["routing"]:
        for expected in case.get("expected", []) + case.get("forbidden", []):
            if expected not in names:
                fail(f"eval/cases.json: case {case['id']} names unknown playbook {expected}")
    return names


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


if __name__ == "__main__":
    lines = check_frontmatter()
    names = check_playbooks()
    links = check_links()
    check_mirror()
    check_package_contents()
    if errors:
        print("\n".join(f"FAIL {e}" for e in errors))
        sys.exit(1)
    print(f"OK: frontmatter, {len(names)} playbooks, {links} internal links, mirror; SKILL.md {lines} lines")
