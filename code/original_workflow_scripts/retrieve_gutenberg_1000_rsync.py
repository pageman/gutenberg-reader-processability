#!/usr/bin/env python3
"""Respectfully retrieve the 1,000-work corpus through Gutenberg's rsync mirror."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_expansion/verified/gutenberg_1000_reader_processability_corpus.csv")
ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet")
TEXT_DIR = ROOT / "source_texts"
LOG_PATH = ROOT / "retrieval_log.json"
EARLIER_CACHE = Path("/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment/source_texts")
REMOTE = "rsync.ibiblio.org::gutenberg-epub"
MIN_DELAY_SECONDS = 1.0


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_log() -> dict:
    if LOG_PATH.exists():
        return json.loads(LOG_PATH.read_text(encoding="utf-8"))
    return {
        "policy": {
            "source": "https://www.gutenberg.org/help/mirroring.html",
            "method": "Documented rsync generated-content mirror",
            "workers": 1,
            "minimum_delay_seconds": MIN_DELAY_SECONDS,
            "cache_and_resume": True,
            "no_human_page_crawling": True,
            "no_ip_rotation": True,
            "no_access_control_bypass": True,
        },
        "records": [],
    }


def save_log(log: dict) -> None:
    LOG_PATH.write_text(json.dumps(log, indent=2), encoding="utf-8")


def record_ok(path: Path) -> bool:
    return path.exists() and path.stat().st_size > 1000


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    log = load_log()
    known = {record["gutenberg_id"]: record for record in log["records"]}
    with SOURCE.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    for index, row in enumerate(rows, 1):
        eid = row["gutenberg_id"].strip()
        title = row["title"]
        target = TEXT_DIR / f"pg{eid}.txt"
        if record_ok(target):
            known[eid] = {"gutenberg_id": eid, "title": title, "status": "cached", "bytes": target.stat().st_size, "checked_at": utc_now()}
            print(f"[{index}/1000] cached #{eid} {title[:56]}")
            continue

        earlier = EARLIER_CACHE / f"pg{eid}.txt"
        if record_ok(earlier):
            shutil.copy2(earlier, target)
            known[eid] = {"gutenberg_id": eid, "title": title, "status": "copied_from_prior_cache", "bytes": target.stat().st_size, "checked_at": utc_now(), "source": str(earlier)}
            print(f"[{index}/1000] copied #{eid} {title[:56]}")
            continue

        remote_path = f"{REMOTE}/{eid}/pg{eid}.txt"
        started = time.monotonic()
        print(f"[{index}/1000] retrieve #{eid} {title[:56]}", flush=True)
        result = subprocess.run(["rsync", "-a", "--partial", "--timeout=90", remote_path, str(target)], capture_output=True, text=True)
        if result.returncode == 0 and record_ok(target):
            status = {"gutenberg_id": eid, "title": title, "status": "retrieved", "bytes": target.stat().st_size, "checked_at": utc_now(), "remote": remote_path}
        else:
            target.unlink(missing_ok=True)
            status = {"gutenberg_id": eid, "title": title, "status": "primary_text_missing", "checked_at": utc_now(), "remote": remote_path, "returncode": result.returncode, "stderr": result.stderr[-600:]}
        known[eid] = status
        log["records"] = [known[key] for key in sorted(known, key=lambda value: int(value))]
        save_log(log)
        wait = max(0.0, MIN_DELAY_SECONDS - (time.monotonic() - started))
        if wait:
            time.sleep(wait)

    statuses = {}
    for record in known.values():
        statuses[record["status"]] = statuses.get(record["status"], 0) + 1
    log["summary"] = {"total": len(rows), "status_counts": statuses, "available_local": sum(count for key, count in statuses.items() if key in {"retrieved", "cached", "copied_from_prior_cache"}), "completed_at": utc_now()}
    save_log(log)
    print(json.dumps(log["summary"], indent=2))


if __name__ == "__main__":
    main()
