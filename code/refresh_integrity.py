#!/usr/bin/env python3
"""Refresh the repository manifest and SHA-256 sums after an intentional release edit."""
from __future__ import annotations

import hashlib
import json
import subprocess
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
    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z"],
        check=True,
        capture_output=True,
    ).stdout.split(b"\0")
    for raw_path in sorted(path for path in tracked if path):
        path = ROOT / raw_path.decode("utf-8")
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
