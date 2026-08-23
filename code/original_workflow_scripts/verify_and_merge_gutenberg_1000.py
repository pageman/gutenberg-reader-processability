#!/usr/bin/env python3
"""Verify and merge the existing 100-work and new 900-work Gutenberg corpora."""

from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_expansion")
CATALOG = ROOT / "raw" / "pg_catalog.csv"
ADDITIONS = ROOT / "selection" / "gutenberg_900_additions.csv"
LEGACY = Path("/home/ubuntu/work_stage_intelligence/gutenberg_100_corpus/gutenberg_100_candidates.csv")
OUT = ROOT / "verified"
OUT.mkdir(parents=True, exist_ok=True)


def norm(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"^(the|a|an)\s+", "", value.strip())
    return re.sub(r"[^a-z0-9]+", "", value)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def identity(row: dict[str, str]) -> str:
    return norm(row.get("title", "") or row.get("Title", "")) + "|" + norm(row.get("author", "") or row.get("Authors", ""))


def main() -> None:
    catalog = {row["Text#"].strip(): row for row in read_csv(CATALOG)}
    legacy_raw = read_csv(LEGACY)
    additions = read_csv(ADDITIONS)

    # The historical 100-work file has two distinct Gutenberg editions of
    # Milton's Paradise Lost. Keep the first occurrence and record the
    # replacement so the final corpus is unique at title-author level.
    legacy: list[dict[str, str]] = []
    legacy_seen = set()
    legacy_duplicates: list[dict[str, str]] = []
    for row in legacy_raw:
        key = identity(row)
        if key in legacy_seen:
            legacy_duplicates.append(row)
            continue
        legacy_seen.add(key)
        legacy.append(row)

    failures: list[dict[str, str]] = []
    for row in additions:
        eid = row["gutenberg_id"].strip()
        metadata = catalog.get(eid)
        if not metadata:
            failures.append({"gutenberg_id": eid, "reason": "missing from official catalog"})
            continue
        if metadata.get("Type") != "Text":
            failures.append({"gutenberg_id": eid, "reason": f"catalog Type={metadata.get('Type')}"})
        if metadata.get("Language") != "en":
            failures.append({"gutenberg_id": eid, "reason": f"catalog Language={metadata.get('Language')}"})

    all_rows: list[dict[str, str]] = []
    for row in legacy:
        all_rows.append({
            "corpus_segment": "original_100",
            "family": row["family"],
            "title": row["title"],
            "author": row["author"],
            "gutenberg_id": row["gutenberg_id"],
            "url": row["url"],
            "language": catalog.get(row["gutenberg_id"], {}).get("Language", "catalog not rechecked"),
            "subjects": catalog.get(row["gutenberg_id"], {}).get("Subjects", ""),
            "locc": catalog.get(row["gutenberg_id"], {}).get("LoCC", ""),
            "bookshelves": catalog.get(row["gutenberg_id"], {}).get("Bookshelves", ""),
            "friction_type": row["friction_type"],
            "rationale": row["rationale"],
            "adaptation_limit": row["adaptation_limit"],
            "priority": "P1" if "replacement" not in row.get("replacement_note", "").lower() else "P2",
            "catalog_source": "Project Gutenberg record previously verified",
            "availability_status": "Canonical Gutenberg link previously checked during 100-work corpus build",
        })
    for row in additions:
        row = dict(row)
        row["corpus_segment"] = "new_900"
        all_rows.append(row)

    # Restore the planned total with one official-catalog fallback after the
    # duplicate-edition repair. The choice favours a distinct English poetry
    # record and is labeled as a provenance repair rather than an original item.
    if len(all_rows) == 999 and legacy_duplicates:
        protected_ids = {row["gutenberg_id"] for row in all_rows}
        protected_keys = {identity(row) for row in all_rows}
        fallback = None
        for eid, metadata in sorted(catalog.items(), key=lambda item: int(item[0])):
            title = metadata.get("Title", "")
            subjects = metadata.get("Subjects", "")
            if eid in protected_ids or metadata.get("Type") != "Text" or metadata.get("Language") != "en":
                continue
            if "English poetry" not in subjects or any(token in title.lower() for token in ("volume", "collected works", "complete works")):
                continue
            candidate = {"title": title, "author": metadata.get("Authors", "")}
            if identity(candidate) in protected_keys or "milton" in candidate["author"].lower():
                continue
            fallback = metadata
            break
        if not fallback:
            raise RuntimeError("No unique official-catalog fallback was available for legacy duplicate repair")
        eid = fallback["Text#"].strip()
        all_rows.append({
            "corpus_segment": "legacy_duplicate_repair",
            "family": "Drama, verse, and performance-dependent literature",
            "title": fallback.get("Title", "").strip(),
            "author": fallback.get("Authors", "").strip() or "Unattributed in catalog",
            "gutenberg_id": eid,
            "url": f"https://www.gutenberg.org/ebooks/{eid}",
            "language": fallback.get("Language", ""),
            "subjects": fallback.get("Subjects", ""),
            "locc": fallback.get("LoCC", ""),
            "bookshelves": fallback.get("Bookshelves", ""),
            "friction_type": "compressed poetic language and performance-dependent form",
            "rationale": "This verified catalog record replaces a duplicate edition in the original list and contributes a distinct work with poetic compression, historical language, and form-dependent reading demands.",
            "adaptation_limit": "Preserve lineation, rhythm, and ambiguity; provide annotation and performance guidance rather than a prose substitute.",
            "priority": "P1",
            "catalog_source": "Project Gutenberg pg_catalog.csv",
            "availability_status": "Official catalog record Type=Text; added as a transparent uniqueness repair for a duplicate historical corpus entry",
        })

    ids = [row["gutenberg_id"].strip() for row in all_rows]
    id_dupes = sorted([eid for eid, n in Counter(ids).items() if n > 1])
    work_keys = [norm(row["title"]) + "|" + norm(row["author"]) for row in all_rows]
    work_dupes = sorted([key for key, n in Counter(work_keys).items() if n > 1])
    if failures or len(all_rows) != 1000 or id_dupes or work_dupes:
        raise RuntimeError(json.dumps({"failures": failures, "records": len(all_rows), "id_dupes": id_dupes[:10], "work_dupes": work_dupes[:10]}, indent=2))

    all_rows.sort(key=lambda row: (row["corpus_segment"], row["family"], int(row["gutenberg_id"])))
    fieldnames = [
        "corpus_segment", "family", "title", "author", "gutenberg_id", "url", "language", "subjects", "locc", "bookshelves",
        "friction_type", "rationale", "adaptation_limit", "priority", "catalog_source", "availability_status",
    ]
    with (OUT / "gutenberg_1000_reader_processability_corpus.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)
    with (OUT / "gutenberg_1000_reader_processability_corpus.json").open("w", encoding="utf-8") as fh:
        json.dump({"records": all_rows}, fh, indent=2)

    family_counts = Counter(row["family"] for row in all_rows)
    segment_counts = Counter(row["corpus_segment"] for row in all_rows)
    priority_counts = Counter(row["priority"] for row in all_rows)
    verification = {
        "official_catalog_url": "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv",
        "catalog_rows": len(catalog),
        "total_records": len(all_rows),
        "original_records": segment_counts["original_100"],
        "new_records": segment_counts["new_900"],
        "legacy_duplicate_repair_records": segment_counts["legacy_duplicate_repair"],
        "legacy_duplicate_records_removed": [{"gutenberg_id": row["gutenberg_id"], "title": row["title"], "author": row["author"]} for row in legacy_duplicates],
        "unique_ids": len(set(ids)),
        "unique_title_author_keys": len(set(work_keys)),
        "addition_catalog_validation_failures": failures,
        "family_counts": dict(sorted(family_counts.items())),
        "priority_counts": dict(sorted(priority_counts.items())),
        "validation_statement": "All 900 additions resolve to Type=Text, Language=en records in Project Gutenberg's official CSV catalog. The expansion validation avoids individual webpage crawling; file-level retrieval is a separate future stage.",
    }
    with (OUT / "corpus_verification.json").open("w", encoding="utf-8") as fh:
        json.dump(verification, fh, indent=2)

    names, counts = zip(*sorted(family_counts.items(), key=lambda item: item[1], reverse=True))
    fig, ax = plt.subplots(figsize=(12, 13))
    bars = ax.barh(range(len(names)), counts, color=["#9a4b2f" if n == 36 else "#23364f" for n in counts])
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Works in corpus")
    ax.set_title("Project Gutenberg 1,000-Work Reader-Processability Corpus\nFamily Balance and Expansion Contribution")
    ax.axvline(36, color="#a37d2d", linestyle="--", linewidth=1, label="New-family addition target (36)")
    for i, bar in enumerate(bars):
        ax.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2, str(counts[i]), va="center", fontsize=8)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT / "gutenberg_1000_family_balance.png", dpi=200)
    print(json.dumps({"records": len(all_rows), "families": len(family_counts), "id_dupes": len(id_dupes), "work_dupes": len(work_dupes)}, indent=2))


if __name__ == "__main__":
    main()
