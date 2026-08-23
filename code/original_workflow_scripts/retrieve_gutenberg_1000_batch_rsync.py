#!/usr/bin/env python3
"""Fetch missing Gutenberg texts through one documented rsync batch session."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_expansion/verified/gutenberg_1000_reader_processability_corpus.csv")
ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet")
TEXT_DIR = ROOT / "source_texts"
STAGING = ROOT / "batch_staging"
LOG_PATH = ROOT / "retrieval_log.json"
REMOTE = "rsync.ibiblio.org::gutenberg-epub/"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def usable(path: Path) -> bool:
    return path.exists() and path.stat().st_size > 1000


def main() -> None:
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    STAGING.mkdir(parents=True, exist_ok=True)
    with SOURCE.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    log = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else {"records": [], "policy": {}}
    known = {record["gutenberg_id"]: record for record in log.get("records", [])}

    pending = []
    for row in rows:
        eid = row["gutenberg_id"]
        if usable(TEXT_DIR / f"pg{eid}.txt"):
            continue
        pending.append(row)
    file_list = ROOT / "remaining_generated_text_paths.txt"
    file_list.write_text("\n".join(f"{row['gutenberg_id']}/pg{row['gutenberg_id']}.txt" for row in pending) + "\n", encoding="utf-8")

    command = [
        "rsync", "-a", "--partial", "--timeout=180", "--bwlimit=2000", "--ignore-missing-args",
        "--files-from=" + str(file_list), REMOTE, str(STAGING) + "/",
    ]
    print(json.dumps({"pending": len(pending), "method": "single documented rsync batch", "command_shape": "rsync --files-from"}, indent=2))
    completed = subprocess.run(command, capture_output=True, text=True)
    (ROOT / "batch_rsync_stdout.log").write_text(completed.stdout[-12000:], encoding="utf-8")
    (ROOT / "batch_rsync_stderr.log").write_text(completed.stderr[-12000:], encoding="utf-8")

    retrieved = 0
    missing = 0
    for row in pending:
        eid = row["gutenberg_id"]
        source = STAGING / eid / f"pg{eid}.txt"
        target = TEXT_DIR / f"pg{eid}.txt"
        if usable(source):
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(target))
            known[eid] = {"gutenberg_id": eid, "title": row["title"], "status": "retrieved_batch_rsync", "bytes": target.stat().st_size, "checked_at": now(), "remote": f"{REMOTE}{eid}/pg{eid}.txt"}
            retrieved += 1
        else:
            known[eid] = {"gutenberg_id": eid, "title": row["title"], "status": "primary_text_missing_batch", "checked_at": now(), "remote": f"{REMOTE}{eid}/pg{eid}.txt", "batch_returncode": completed.returncode}
            missing += 1
    # Preserve preexisting cached records while writing canonical order.
    log["policy"]["batch_method"] = "One rsync --files-from session for remaining generated-text paths; no human-page crawling"
    log["batch_summary"] = {"requested": len(pending), "retrieved": retrieved, "primary_text_missing": missing, "returncode": completed.returncode, "completed_at": now()}
    log["records"] = [known[eid] for eid in sorted(known, key=lambda value: int(value))]
    log["summary"] = {"total": len(rows), "local_primary_texts": sum(usable(TEXT_DIR / f"pg{row['gutenberg_id']}.txt") for row in rows), "pending_primary_fallback": missing, "completed_at": now()}
    LOG_PATH.write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(json.dumps(log["batch_summary"], indent=2))


if __name__ == "__main__":
    main()
