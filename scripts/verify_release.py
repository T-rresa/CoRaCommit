#!/usr/bin/env python3
"""Verify that release/coracommit-2.1.0-bundle.zip matches the working tree.

Checks:
  * required documentation, scripts, and experiment inputs are present;
  * documentation and scripts in the bundle are byte-identical to the tree;
  * the internal packaging plan is not shipped;
  * checksums.txt uses relative file names and the hashes match;
  * the bundled .vsix is not older than the extension sources.

Usage:
  python scripts/verify_release.py
"""

import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "release"
BUNDLE = RELEASE / "coracommit-2.1.0-bundle.zip"
VSIX = RELEASE / "coracommit-2.1.0.vsix"

REQUIRED = [
    "README.md",
    "DEPLOY.md",
    "docs/REPRODUCE.md",
    "docs/QUICKSTART.md",
    "docs/USER_GUIDE.md",
    "docs/images/sidebar.png",
    "docs/images/candidates.png",
    "docs/images/leaderboard.png",
    "scripts/install.sh",
    "scripts/install.ps1",
    "scripts/prepare_repro.sh",
    "scripts/prepare_repro.ps1",
    "experiment/results/p2_495/leakage_test_495.jsonl",
    "experiment/results/p2_495/top5_p2_strict_495.jsonl.gz",
    "experiment/results/p2_495/p2_tool_495_5ex.jsonl",
    "experiment/results/p2_495/p2_tool_495_noretrieval.jsonl",
    "experiment/results/p2_495/merged_aligned_945_scored_hf.jsonl",
]

MUST_MATCH = ["README.md", "DEPLOY.md", "docs", "scripts"]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    errors = []
    if not BUNDLE.exists():
        print(f"FAIL missing bundle: {BUNDLE}")
        return 1

    with zipfile.ZipFile(BUNDLE) as archive:
        names = set(archive.namelist())

        for name in REQUIRED:
            if name not in names:
                errors.append(f"missing from bundle: {name}")

        if "docs/PACKAGING_AND_DOCS_PLAN.md" in names:
            errors.append("internal plan document shipped: docs/PACKAGING_AND_DOCS_PLAN.md")

        for rel in MUST_MATCH:
            path = ROOT / rel
            if path.is_dir():
                for disk_file in sorted(path.rglob("*")):
                    if not disk_file.is_file():
                        continue
                    rel_name = disk_file.relative_to(ROOT).as_posix()
                    if rel_name not in names:
                        errors.append(f"missing from bundle: {rel_name}")
                        continue
                    if archive.read(rel_name) != disk_file.read_bytes():
                        errors.append(f"stale in bundle: {rel_name}")
            else:
                if rel not in names:
                    errors.append(f"missing from bundle: {rel}")
                elif archive.read(rel) != path.read_bytes():
                    errors.append(f"stale in bundle: {rel}")

        if "release/coracommit-2.1.0.vsix" in names:
            bundle_vsix = archive.getinfo("release/coracommit-2.1.0.vsix")
            vsix_mtime = bundle_vsix.date_time
        else:
            errors.append("missing from bundle: release/coracommit-2.1.0.vsix")
            vsix_mtime = None

    checksums = RELEASE / "checksums.txt"
    if not checksums.exists():
        errors.append("missing release/checksums.txt")
    else:
        for line in checksums.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, name = line.split(maxsplit=1)
            name = name.lstrip("*")
            if "/" in name or "\\" in name or ":" in name:
                errors.append(f"checksums.txt uses a non-relative name: {name}")
                continue
            target = RELEASE / name
            if not target.exists():
                errors.append(f"checksums.txt names a missing file: {name}")
            elif sha256(target.read_bytes()) != digest:
                errors.append(f"checksum mismatch: {name}")

    if VSIX.exists():
        newest_source = max(
            (p.stat().st_mtime for p in (ROOT / "vscode_extension" / "src").rglob("*") if p.is_file()),
            default=0,
        )
        newest_source = max(newest_source, (ROOT / "vscode_extension" / "package.json").stat().st_mtime)
        if VSIX.stat().st_mtime < newest_source:
            errors.append("release .vsix is older than vscode_extension sources; rebuild it")

    if errors:
        print("Release verification FAILED")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("Release verification passed")
    print(f"  bundle: {BUNDLE.name} ({BUNDLE.stat().st_size} bytes)")
    print(f"  checksums: relative names, hashes match")
    print(f"  docs/scripts: byte-identical to the working tree")
    return 0


if __name__ == "__main__":
    sys.exit(main())