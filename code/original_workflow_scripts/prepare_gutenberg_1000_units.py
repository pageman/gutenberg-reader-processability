#!/usr/bin/env python3
"""Prepare fixed source cards and eligibility labels for the 1,000-work gauntlet."""

from __future__ import annotations

import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet")
CORPUS = ROOT / "gauntlet_1000_corpus.csv"
TEXT_DIR = ROOT / "source_texts"
OUT = ROOT / "baseline"

TECH_MARKERS = (
    "Mathematics, physics", "Science, mathematics", "Chemistry, materials", "Medicine, surgery",
    "Engineering, architecture", "Agriculture, horticulture", "Natural history, botany", "Reference works",
)


def clean_gutenberg(text: str) -> str:
    start = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", text, re.I | re.S)
    if start:
        text = text[start.end():]
    end = re.search(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", text, re.I | re.S)
    if end:
        text = text[:end.start()]
    return text.strip()


def paragraphs(text: str) -> list[str]:
    candidates = [re.sub(r"\s+", " ", item).strip() for item in re.split(r"\n\s*\n", text)]
    return [item for item in candidates if len(item) >= 240 and not item.isupper()]


def feature_profile(text: str) -> dict:
    words = re.findall(r"\b[\w'-]+\b", text)
    sentences = [item.strip() for item in re.split(r"(?<=[.!?])\s+", text) if item.strip()]
    lengths = [len(re.findall(r"\b[\w'-]+\b", item)) for item in sentences]
    return {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "mean_sentence_words": round(statistics.mean(lengths), 2) if lengths else 0,
        "long_sentence_share": round(sum(length > 30 for length in lengths) / len(lengths), 4) if lengths else 0,
        "mean_word_chars": round(statistics.mean([len(word) for word in words]), 2) if words else 0,
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with CORPUS.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    cards = []
    for index, row in enumerate(rows, 1):
        eid = row["gutenberg_id"]
        raw = (TEXT_DIR / f"pg{eid}.txt").read_text(encoding="utf-8", errors="replace")
        text = clean_gutenberg(raw)
        paras = paragraphs(text)
        initial = "\n\n".join(paras[:3])[:9000]
        candidate_window = paras[:min(100, len(paras))] or [text[:6000]]
        high = max(candidate_window, key=lambda item: (len(re.findall(r"\b[\w'-]+\b", item)) / max(1, len(re.split(r"[.!?]", item))), len(item)))[:5000]
        eligible = any(marker in row["family"] for marker in TECH_MARKERS)
        card = {
            "index": index,
            "gutenberg_id": eid,
            "title": row["title"],
            "author": row["author"],
            "family": row["family"],
            "url": row["url"],
            "friction_type": row["friction_type"],
            "rationale": row["rationale"],
            "adaptation_limit": row["adaptation_limit"],
            "source_excerpt": initial,
            "high_friction_excerpt": high,
            "features": feature_profile(text),
            "ste_eligible": eligible,
        }
        cards.append(card)
    (OUT / "source_cards.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2), encoding="utf-8")
    with (OUT / "baseline_features.csv").open("w", newline="", encoding="utf-8") as fh:
        fieldnames = ["gutenberg_id", "title", "family", "ste_eligible", "word_count", "sentence_count", "mean_sentence_words", "long_sentence_share", "mean_word_chars"]
        writer = csv.DictWriter(fh, fieldnames=fieldnames); writer.writeheader()
        for card in cards:
            writer.writerow({"gutenberg_id": card["gutenberg_id"], "title": card["title"], "family": card["family"], "ste_eligible": card["ste_eligible"], **card["features"]})
    summary = {"source_cards": len(cards), "ste_eligible": sum(card["ste_eligible"] for card in cards), "baseline_measurement": "Full texts measured deterministically; companion generation uses fixed source cards with source and high-friction excerpts."}
    (OUT / "baseline_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
