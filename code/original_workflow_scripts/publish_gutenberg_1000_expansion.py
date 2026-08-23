#!/usr/bin/env python3
"""Publish the verified 1,000-work Gutenberg expansion as reports and data artifacts."""

from __future__ import annotations

import csv
import html
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_expansion")
VERIFIED = ROOT / "verified"
OUT = ROOT / "report"
EXPORT = OUT / "export"
OUT.mkdir(parents=True, exist_ok=True)
EXPORT.mkdir(parents=True, exist_ok=True)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def md_to_html(md: str) -> str:
    import markdown
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"])
    css = """
    <style>
      @page { size: A4; margin: 1.6cm; }
      body { font-family: Georgia, serif; color: #1e2733; line-height: 1.45; max-width: 1050px; margin: 0 auto; padding: 26px; }
      h1,h2,h3 { font-family: 'Helvetica Neue', Arial, sans-serif; color:#17324d; page-break-after: avoid; }
      h1 { font-size: 30px; border-bottom: 5px solid #a94d2d; padding-bottom: 12px; }
      h2 { font-size: 21px; margin-top: 28px; border-bottom: 1px solid #c8d1d9; padding-bottom: 6px; }
      table { border-collapse: collapse; width: 100%; font-size: 9.4pt; margin: 15px 0; page-break-inside: avoid; }
      th { background: #17324d; color: white; font-family: Arial, sans-serif; text-align: left; }
      th,td { padding: 6px; border: 1px solid #ccd5dd; vertical-align: top; }
      tr:nth-child(even) { background:#f4f6f7; }
      blockquote { margin: 18px 0; padding: 10px 16px; background:#f8efe9; border-left: 5px solid #a94d2d; }
      .meta { color:#5d6973; font-family: Arial,sans-serif; font-size: 10pt; }
      img { max-width: 100%; height: auto; display: block; margin: 18px auto 6px; }
      code { font-family: 'Courier New', monospace; background:#f2f4f5; padding: 1px 3px; }
      a { color:#8a3b24; }
    </style>
    """
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Gutenberg 1,000-Work Expansion</title>{css}</head><body>{body}</body></html>"


def main() -> None:
    records = read_csv(VERIFIED / "gutenberg_1000_reader_processability_corpus.csv")
    verification = json.loads((VERIFIED / "corpus_verification.json").read_text(encoding="utf-8"))
    family_counts = Counter(row["family"] for row in records)
    priority_counts = Counter(row["priority"] for row in records)
    segment_counts = Counter(row["corpus_segment"] for row in records)

    family_table = "\n".join(
        f"| {family} | {count} | {sum(1 for row in records if row['family']==family and row['priority']=='P1')} |"
        for family, count in sorted(family_counts.items())
    )
    samples = "\n".join(
        f"| [{row['title']}](https://www.gutenberg.org/ebooks/{row['gutenberg_id']}) | {row['author']} | {row['family']} | {row['friction_type']} | {row['priority']} |"
        for row in sorted(records, key=lambda r: (r['priority'] != 'P1', r['family'], int(r['gutenberg_id'])))[:30]
    )
    report = f"""# Project Gutenberg 1,000-Work Reader-Processability Corpus

**Author:** Manus AI  
**Expansion date:** 2026-08-21  
**Corpus scope:** 100 previously verified works plus 900 new official-catalog selections  
**Metadata source:** [Project Gutenberg weekly catalog CSV](https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv)

## Summary

This expansion grows the high-friction Project Gutenberg corpus from **100 to 1,000 distinct English-language textual records**. The 900 additions were selected from Project Gutenberg’s official offline catalog, not by crawling human-facing ebook pages. Each addition is a catalog record with `Type=Text` and `Language=en`, has a canonical ebook URL, belongs to a declared reader-friction family, and carries a preservation-safe adaptation limit. [1]

The corpus is a **research and editorial candidate set**, not a ranking of literary merit or a claim that every work is inherently unreadable. “High friction” means that a general adult reader is likely to need extra support because of historical language, technical prerequisites, nonlinear reference structure, conceptual density, form-dependent meaning, or cultural and historical distance.

> The corpus identifies where a reader companion, annotation layer, glossary, route map, or task guide may reduce avoidable effort. It does not license replacement of an original work, historical claim, or artistic form.

## Verification and provenance

| Check | Result |
|---|---:|
| Total corpus records | {verification['total_records']} |
| Original-corpus records retained | {verification['original_records']} |
| New additions from official catalog | {verification['new_records']} |
| Duplicate-edition repair records | {verification['legacy_duplicate_repair_records']} |
| Unique Gutenberg identifiers | {verification['unique_ids']} |
| Unique normalized title-author keys | {verification['unique_title_author_keys']} |
| Addition catalog validation failures | {len(verification['addition_catalog_validation_failures'])} |
| Corpus families | {len(family_counts)} |

One duplicate edition of *Paradise Lost* in the original 100-work list was repaired transparently: one edition was retained and a distinct official-catalog English-poetry record was added. This preserves the planned corpus size without treating two Gutenberg editions of the same title and author as independent works.

![Figure 1. Family balance chart. A horizontal bar chart compares all 35 corpus families. Orange bars mark the new 36-work family target; blue bars show legacy or repair contributions.](../verified/gutenberg_1000_family_balance.png)

*Figure 1. The corpus uses broad family balance rather than a claim that all traditions have identical reader-friction levels. The 25 expansion families each contribute 36 additions; legacy families retain their original ten-work composition except for the documented duplicate repair.*

## Corpus-family balance

| Family | Works | P1 candidates |
|---|---:|---:|
{family_table}

## Selection rules

The expansion selected only English-language `Text` records in the official catalog and excluded the existing 100 Gutenberg identifiers. The selector also removed normalized title-author duplicates, collapsed volume/year serial labels, and limited each author to four selections per expansion family. The output therefore has **no duplicate identifier** and **no duplicate normalized title-author key**.

The catalog alone establishes record availability, language, and broad subject metadata. It does not establish original print date, a canonical print edition, a verified full-text length, modern factual accuracy, or reader-comprehension outcomes. Project Gutenberg itself cautions that its ebook metadata tracks release information rather than all historical source-edition details. [1]

## Reader-friction and adaptation boundary

The corpus assigns each work a family-level friction profile and a work-specific metadata rationale. A valid adaptation must be source-linked and genre-aware. Poetry, drama, fiction, philosophy, theology, law, and historical narrative usually require annotation, context, performance support, or layered guides rather than a rewritten substitute. Historical technical, medical, domestic, agricultural, and engineering works require an explicit safety and historical-context boundary; they must not be republished as current advice or procedures.

The priority label is an editorial triage label, not a scholarly quality score. **P1** designates a strong candidate for a reader-processability audit plus a layered reader companion. **P2** designates a guided-edition or annotation candidate after a more specific use-case review.

## Representative P1 candidates

| Work | Author | Family | Primary friction | Tier |
|---|---|---|---|---|
{samples}

## Files and reuse

The complete 1,000-work corpus appears in the CSV and JSON files. The annotated catalog provides all titles, authors, canonical Gutenberg URLs, subjects, family assignments, friction profiles, rationales, adaptation limits, priority tiers, and provenance. The selection script, official catalog snapshot, and verification file are retained so the corpus can be refreshed, inspected, or narrowed for a future reader study.

## References

[1]: https://www.gutenberg.org/ebooks/offline_catalogs.html "Project Gutenberg, Offline Catalogs and Feeds"
[2]: https://www.gutenberg.org/help/mirroring.html "Project Gutenberg, Mirroring How-To"
"""
    (OUT / "gutenberg_1000_expansion_report.md").write_text(report, encoding="utf-8")

    lines = [
        "# Project Gutenberg 1,000-Work Annotated Reader-Processability Catalog",
        "",
        "This machine-readable companion catalog lists all 1,000 verified Gutenberg candidates. Each link leads to the canonical Project Gutenberg ebook record. Family-level friction profiles and adaptation boundaries identify appropriate reader support without treating the source work as defective or replaceable.",
        "",
        "| # | Work | Author | Family | Friction profile | Tier |",
        "|---:|---|---|---|---|---|",
    ]
    for i, row in enumerate(records, start=1):
        title = row["title"].replace("|", "\\|")
        author = row["author"].replace("|", "\\|")
        lines.append(f"| {i} | [{title}]({row['url']}) | {author} | {row['family']} | {row['friction_type']} | {row['priority']} |")
    (OUT / "gutenberg_1000_annotated_catalog.md").write_text("\n".join(lines), encoding="utf-8")

    for name, text in [("gutenberg_1000_expansion_report", report), ("gutenberg_1000_annotated_catalog", "\n".join(lines))]:
        (OUT / f"{name}.html").write_text(md_to_html(text), encoding="utf-8")

    asset_register = """# Visual Asset Register

| File | Description | Suggested caption |
|---|---|---|
| `gutenberg_1000_family_balance.png` | Horizontal bar chart showing the count of works in every corpus family. The dashed reference line marks the 36-work addition target for each of the 25 expansion families. | **Figure 1. Family balance in the Project Gutenberg 1,000-work reader-processability corpus.** The expansion imposes breadth across traditions rather than treating one genre as the sole source of reading friction. |
"""
    (OUT / "visual_asset_register.md").write_text(asset_register, encoding="utf-8")
    print(json.dumps({"report": str(OUT / 'gutenberg_1000_expansion_report.md'), "catalog": str(OUT / 'gutenberg_1000_annotated_catalog.md'), "records": len(records)}, indent=2))


if __name__ == "__main__":
    main()
