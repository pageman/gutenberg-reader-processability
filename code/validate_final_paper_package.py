#!/usr/bin/env python3
"""Validate content, citations, formats, and assets in the final paper package."""
from __future__ import annotations

import json
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_final_paper")
OUT = ROOT / "final_outputs"
TEX = ROOT / "final_paper.tex"
PDF = ROOT / "final_paper.pdf"
BASE = "source_preserving_reader_companions_bounded_refinement_gutenberg"
RELEASE = Path("/home/ubuntu/work_stage_intelligence/gutenberg_reader_processability_repository_release_v1")
REQUIRED_FIGURES = [
    "expanded_variant_comparison.png",
    "expanded_criterion_heatmap.png",
    "bounded_loop_convergence.png",
    "before_after_bounded_loop_comparison.png",
]
REQUIRED_TEXT = [
    "Source-Preserving Reader Companions and Bounded Refinement",
    "Paul Pajo",
    "paulamerigo.pajojr@benilde.edu.ph",
    "Thanks to AI/LLM model Manus 1.6 for the drafting, formatting and solutioning of this paper.",
    "5,272 artifacts",
    "3,000 further candidate companions",
    "188 strictly higher-scoring",
    "3.9384/4",
    "1.7\\%",
    "1.0\\%",
    "Skills and Workflow Appendix",
    "Complete Reader-Processability Dimension Register",
    "R100",
    "Repository Release Contents and Reproduction Boundaries",
    "data/refinement\\_loops/",
]


def main() -> None:
    text = TEX.read_text(encoding="utf-8")
    cited = set(re.findall(r"\\cite\{([^}]+)\}", text))
    cited_keys = {key.strip() for group in cited for key in group.split(",")}
    bib_keys = set(re.findall(r"\\bibitem\{([^}]+)\}", text))
    formats = ["tex", "pdf", "md", "txt", "html", "docx"]
    output_files = {ext: OUT / f"{BASE}.{ext}" for ext in formats}
    pdfinfo = subprocess.run(["pdfinfo", str(PDF)], check=True, capture_output=True, text=True).stdout
    docx_valid = False
    docx_title_present = False
    with zipfile.ZipFile(output_files["docx"]) as archive:
        docx_valid = "word/document.xml" in archive.namelist()
        if docx_valid and "docProps/core.xml" in archive.namelist():
            core_metadata = archive.read("docProps/core.xml").decode("utf-8", errors="replace")
            docx_title_present = "Source-Preserving Reader Companions and Bounded Refinement" in core_metadata
    portable_report_path = RELEASE / "docs" / "portable_verification_report.json"
    portable_report = json.loads(portable_report_path.read_text(encoding="utf-8")) if portable_report_path.exists() else {}
    checks = {
        "source_exists": TEX.exists(),
        "embedded_bibliography": "\\begin{thebibliography}" in text and not list(ROOT.glob("*.bib")),
        "citation_key_parity": cited_keys == bib_keys,
        "required_manuscript_text": all(value in text for value in REQUIRED_TEXT),
        "all_four_figure_references": all(name in text for name in REQUIRED_FIGURES),
        "all_four_figure_files": all((ROOT / "figures" / name).exists() for name in REQUIRED_FIGURES),
        "all_six_formats_exist": all(path.exists() and path.stat().st_size > 0 for path in output_files.values()),
        "asset_register_exists": (OUT / "visual_asset_register.md").exists(),
        "pdf_readable": "Pages:" in pdfinfo and "Title:" in pdfinfo,
        "pdf_title_matches": "Source-Preserving Reader Companions and Bounded Refinement" in pdfinfo,
        "docx_is_valid_zip": docx_valid,
        "docx_contains_title": docx_title_present,
        "published_figure_copies": all((OUT / "figures" / name).exists() for name in REQUIRED_FIGURES),
        "repository_release_exists": RELEASE.exists() and (RELEASE / "docs" / "README.md").exists(),
        "repository_portable_verification_passed": portable_report.get("status") == "pass",
    }
    result = {
        "status": "pass" if all(checks.values()) else "fail",
        "checks": checks,
        "cited_keys": sorted(cited_keys),
        "bibliography_keys": sorted(bib_keys),
        "pdfinfo": pdfinfo,
        "format_bytes": {ext: path.stat().st_size if path.exists() else 0 for ext, path in output_files.items()},
    }
    (OUT / "validation_report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
