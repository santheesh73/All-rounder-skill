#!/usr/bin/env python3
"""Build a reproducible release archive of the skill package.

  python3 scripts/package.py [--out dist]

Writes:
  dist/all-rounder-<version>.tar.gz   deterministic (sorted entries, fixed mtime/owner/mode, gzip without timestamp)
  dist/all-rounder-<version>.zip      deterministic (sorted entries, fixed timestamps)
  dist/SHA256SUMS                     checksums of both archives
  dist/FINGERPRINT                    content fingerprint (scripts/fingerprint.py)

The same commit always produces byte-identical archives, so anyone can rebuild a
release and compare checksums. The archive root is `all-rounder/`, ready to copy
into any skills directory.
"""
import argparse
import gzip
import hashlib
import io
import re
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".agents" / "skills" / "all-rounder"
EPOCH = 315532800  # 1980-01-01, the earliest timestamp ZIP can store

import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fingerprint import fingerprint  # noqa: E402


def files():
    return sorted((p for p in SKILL.rglob("*") if p.is_file()), key=lambda p: p.relative_to(SKILL).as_posix())


def version():
    match = re.search(r'^  version: "([^"]+)"', (SKILL / "SKILL.md").read_text(), re.M)
    if not match:
        sys.exit("metadata.version not found in SKILL.md")
    return match.group(1)


def build_tar(target):
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for path in files():
            data = path.read_bytes().replace(b"\r\n", b"\n")
            info = tarfile.TarInfo("all-rounder/" + path.relative_to(SKILL).as_posix())
            info.size, info.mtime, info.mode = len(data), EPOCH, 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(data))
    with open(target, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0, filename="") as gz:
        gz.write(raw.getvalue())


def build_zip(target):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files():
            info = zipfile.ZipInfo("all-rounder/" + path.relative_to(SKILL).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, path.read_bytes().replace(b"\r\n", b"\n"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    ver = version()
    archives = [out / f"all-rounder-{ver}.tar.gz", out / f"all-rounder-{ver}.zip"]
    build_tar(archives[0])
    build_zip(archives[1])
    sums = "".join(f"{hashlib.sha256(a.read_bytes()).hexdigest()}  {a.name}\n" for a in archives)
    (out / "SHA256SUMS").write_text(sums)
    (out / "FINGERPRINT").write_text(fingerprint() + "\n")
    print(sums + f"fingerprint {fingerprint()}")


if __name__ == "__main__":
    main()
