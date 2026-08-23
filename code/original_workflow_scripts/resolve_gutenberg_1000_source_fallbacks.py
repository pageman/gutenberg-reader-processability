#!/usr/bin/env python3
"""Recover missing primary text from EPUB files on the documented rsync mirror."""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet")
LOG_PATH = ROOT / "retrieval_log.json"
TEXT_DIR = ROOT / "source_texts"
EPUB_DIR = ROOT / "fallback_epubs"
REMOTE = "rsync.ibiblio.org::gutenberg-epub"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def strip_markup(raw: str) -> str:
    raw = re.sub(r"<script\b[^>]*>.*?</script>", " ", raw, flags=re.I | re.S)
    raw = re.sub(r"<style\b[^>]*>.*?</style>", " ", raw, flags=re.I | re.S)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    raw = re.sub(r"[ \t]+", " ", raw)
    raw = re.sub(r"\n\s*\n+", "\n\n", raw)
    return raw.strip()


def main() -> None:
    EPUB_DIR.mkdir(parents=True, exist_ok=True)
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    log = json.loads(LOG_PATH.read_text(encoding="utf-8"))
    records = {row["gutenberg_id"]: row for row in log["records"]}
    missing = [row for row in records.values() if row["status"] == "primary_text_missing_batch"]
    resolutions = []
    for row in missing:
        eid = row["gutenberg_id"]
        listing = subprocess.run(["rsync", "--list-only", "--timeout=60", f"{REMOTE}/{eid}/"], capture_output=True, text=True)
        candidates = []
        for line in listing.stdout.splitlines():
            item = line.split()[-1] if line.split() else ""
            if item.lower().endswith(".epub"):
                candidates.append(item)
        preferred = next((item for item in candidates if item == f"pg{eid}.epub"), candidates[0] if candidates else None)
        if not preferred:
            row["status"] = "unavailable_after_epub_fallback"
            row["fallback_checked_at"] = now()
            resolutions.append({"gutenberg_id": eid, "status": row["status"], "available_epubs": candidates})
            continue
        local_epub = EPUB_DIR / f"pg{eid}.epub"
        pull = subprocess.run(["rsync", "-a", "--partial", "--timeout=90", f"{REMOTE}/{eid}/{preferred}", str(local_epub)], capture_output=True, text=True)
        if pull.returncode != 0 or not local_epub.exists():
            row["status"] = "epub_retrieval_failed"
            row["fallback_checked_at"] = now()
            resolutions.append({"gutenberg_id": eid, "status": row["status"], "epub": preferred})
            continue
        chunks = []
        with zipfile.ZipFile(local_epub) as archive:
            names = [name for name in archive.namelist() if name.lower().endswith((".xhtml", ".html", ".htm"))]
            for name in names:
                try:
                    chunks.append(strip_markup(archive.read(name).decode("utf-8", errors="replace")))
                except Exception:
                    continue
        text = "\n\n".join(chunk for chunk in chunks if chunk)
        target = TEXT_DIR / f"pg{eid}.txt"
        if len(text) > 1000:
            target.write_text(text, encoding="utf-8")
            row["status"] = "recovered_from_epub"
            row["bytes"] = target.stat().st_size
            row["fallback_checked_at"] = now()
            row["fallback_remote"] = f"{REMOTE}/{eid}/{preferred}"
            resolutions.append({"gutenberg_id": eid, "status": row["status"], "epub": preferred, "bytes": target.stat().st_size})
        else:
            row["status"] = "epub_text_extraction_failed"
            row["fallback_checked_at"] = now()
            resolutions.append({"gutenberg_id": eid, "status": row["status"], "epub": preferred})

    log["records"] = [records[eid] for eid in sorted(records, key=lambda value: int(value))]
    log["fallback_summary"] = {"attempted": len(missing), "resolutions": resolutions, "completed_at": now()}
    log["summary"]["local_primary_or_epub_texts"] = sum((TEXT_DIR / f"pg{row['gutenberg_id']}.txt").exists() for row in records.values())
    LOG_PATH.write_text(json.dumps(log, indent=2), encoding="utf-8")
    (ROOT / "source_fallback_resolution.json").write_text(json.dumps(log["fallback_summary"], indent=2), encoding="utf-8")
    print(json.dumps(log["fallback_summary"], indent=2))


if __name__ == "__main__":
    main()
