#!/usr/bin/env python3
"""Refresh the repository manifest and SHA-256 sums after an intentional release edit."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs" / "release_manifest.json"
SUMS = ROOT / "docs" / "SHA256SUMS.txt"
EXCLUDED = {MANIFEST.resolve(), SUMS.resolve()}


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def main() -> None:
    rows = []
    lines = []
    for path in sorted(ROOT.rglob("*")):
        if ".git" in path.relative_to(ROOT).parts:
            continue
        if not path.is_file() or path.resolve() in EXCLUDED:
            continue
        relative = path.relative_to(ROOT).as_posix()
        value = digest(path)
        rows.append({"path": relative, "bytes": path.stat().st_size, "sha256": value})
        lines.append(f"{value}  {relative}")
    MANIFEST.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    SUMS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Refreshed integrity records for {len(rows)} files.")


if __name__ == "__main__":
    main()
