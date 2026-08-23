#!/usr/bin/env python3
"""Create or check a local evidence record for the frozen research release."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_sums(root: Path) -> dict[str, object]:
    checksum_file = root / "docs" / "SHA256SUMS.txt"
    missing: list[str] = []
    mismatched: list[str] = []
    count = 0
    for line in checksum_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, relative = line.split("  ", 1)
        path = root / relative
        count += 1
        if not path.is_file():
            missing.append(relative)
        elif file_sha256(path) != expected:
            mismatched.append(relative)
    return {
        "checked_files": count,
        "missing_files": missing,
        "mismatched_files": mismatched,
        "status": "pass" if not missing and not mismatched else "fail",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-write", action="store_true", help="Do not create a dated local report.")
    parser.add_argument("--quiet", action="store_true", help="Suppress passing output for hook use.")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(prefix="gutenberg-attestation-") as directory:
        verifier_report = Path(directory) / "verifier.json"
        command = [sys.executable, str(ROOT / "webhook_verifier" / "trusted_verify_release.py"), str(ROOT), "--output", str(verifier_report)]
        completed = subprocess.run(command, text=True, capture_output=True)
        trusted = json.loads(verifier_report.read_text(encoding="utf-8")) if verifier_report.exists() else {"status": "fail", "error": completed.stderr}

    checksums = check_sums(ROOT)
    report = {
        "attested_at_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "repository": "pageman/gutenberg-reader-processability",
        "trusted_verifier": trusted,
        "checksum_check": checksums,
        "status": "pass" if completed.returncode == 0 and trusted.get("status") == "pass" and checksums["status"] == "pass" else "fail",
    }

    if not args.no_write:
        output = ROOT / "local-verification" / f"manual-attestation-{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        report["report_path"] = str(output.relative_to(ROOT))

    if not args.quiet or report["status"] != "pass":
        print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
