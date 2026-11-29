#!/usr/bin/env python3
"""Print a content fingerprint of the skill package.

SHA-256 over the sorted relative paths of every Markdown file in the package and
their UTF-8 text with LF line endings, with a NUL after each path and each text.
Record it with every evaluation run so results stay tied to the tested content,
even when the run used uncommitted instructions.

  python3 scripts/fingerprint.py [installed-skill-dir]
"""
import hashlib
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / ".agents" / "skills" / "all-rounder"


def fingerprint(root=SKILL):
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*.md"), key=lambda p: p.relative_to(root).as_posix()):
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(text.encode() + b"\0")
    return digest.hexdigest()


if __name__ == "__main__":
    import sys
    # Optional argument: an installed copy (e.g. .claude/skills/all-rounder) to compare with a release.
    print(fingerprint(Path(sys.argv[1]) if len(sys.argv) > 1 else SKILL))
