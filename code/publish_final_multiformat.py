#!/usr/bin/env python3
"""Publish the consolidated Gutenberg paper from its LaTeX master."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_final_paper")
OUT = ROOT / "final_outputs"
TEX = ROOT / "final_paper.tex"
PDF = ROOT / "final_paper.pdf"
BASE = "source_preserving_reader_companions_bounded_refinement_gutenberg"


def run(args: list[str]) -> None:
    subprocess.run(args, cwd=ROOT, check=True)


def write_asset_register() -> None:
    register = """# Visual Asset Register

All four PNGs below are processed experiment outputs staged from the verified analysis workspaces. They are incorporated in the final manuscript and copied unchanged to this publication package.

| Filename | Figure purpose | Description | Suggested caption |
|---|---|---|---|
| `expanded_variant_comparison.png` | Core-condition comparison | Bar chart comparing mean deterministic reader-processability proxy scores for the original high-friction unit, AI-communication, plain-English, source-critical, eligibility-limited ASD-STE100, and extreme-readability-amalgam conditions. | Aggregate reader-processability proxy by artifact condition; the controlled-language state is limited to 272 technical/reference works and values are deterministic proxy outputs, not human outcomes. |
| `expanded_criterion_heatmap.png` | Criterion-family profile | Heatmap showing how each condition distributes support across the ten predeclared reader-processability families, making the distinctive provenance and verification contribution of the source-critical companion visible. | Criterion-family profile across artifact conditions; source-critical companions emphasize evidential boundaries and verification, while amalgams combine eligible support functions. |
| `bounded_loop_convergence.png` | First-loop convergence | Combined line-and-bar chart of the first bounded set: accepted-parent proxy trajectory and accepted refinements by round, documenting the decline from 161 accepted candidates in Round 1 to 17 in Round 2. | First bounded-loop convergence; a 1.7% second-round acceptance rate triggered the predeclared 2% stop rule. |
| `before_after_bounded_loop_comparison.png` | Cross-loop before-versus-after comparison | Line-and-bar chart comparing the accepted-parent mean across both loop sets and the number of accepted candidates, including the second set's ten accepted variants and +0.0008/4 gain. | Before-versus-after trajectory across both bounded refinement sets; the second set's minimal proxy gain and 1.0% acceptance rate support stopping further proxy optimization. |
"""
    (OUT / "visual_asset_register.md").write_text(register, encoding="utf-8")


def main() -> None:
    if not TEX.exists() or not PDF.exists():
        raise FileNotFoundError("Compile final_paper.tex before publishing formats.")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copy2(TEX, OUT / f"{BASE}.tex")
    shutil.copy2(PDF, OUT / f"{BASE}.pdf")

    run(["pandoc", "final_paper.tex", "--from=latex", "--to=markdown", "--standalone", "--wrap=none", "-o", str(OUT / f"{BASE}.md")])
    run(["pandoc", str(OUT / f"{BASE}.md"), "--from=markdown", "--to=plain", "--wrap=auto", "--columns=90", "-o", str(OUT / f"{BASE}.txt")])
    raw_html = OUT / "_raw.html"
    run(["pandoc", "final_paper.tex", "--from=latex", "--to=html5", "--standalone", "--toc", "--toc-depth=3", "--mathjax", "-o", str(raw_html)])
    html = raw_html.read_text(encoding="utf-8")
    css = """<style>
body{font-family:Georgia,serif;max-width:940px;margin:0 auto;padding:2.4rem 2.8rem 4rem;background:#fcfbf8;color:#20221f;line-height:1.65}
h1,h2,h3{font-family:Arial,Helvetica,sans-serif;color:#18364a;line-height:1.25}h1{font-size:2rem;border-bottom:4px solid #b9663f;padding-bottom:.6rem}h2{margin-top:2.2rem;border-left:4px solid #b9663f;padding-left:.65rem}h3{margin-top:1.5rem}
#TOC{background:#eef3f2;border:1px solid #cfd9d5;padding:1rem 1.4rem;margin:1.5rem 0 2.2rem;font-family:Arial,Helvetica,sans-serif;font-size:.94rem}table{border-collapse:collapse;width:100%;font-size:.9rem;margin:1.2rem 0}th{background:#18364a;color:#fff;padding:.55rem;text-align:left}td{padding:.5rem;border-bottom:1px solid #d9d7d1;vertical-align:top}tr:nth-child(even){background:#f4f1eb}figure{margin:1.8rem auto;text-align:center}figure img{max-width:100%;height:auto;border:1px solid #ddd}figcaption{font-size:.9rem;color:#525252;text-align:left;margin-top:.5rem}code{background:#f0eee8;padding:.1rem .3rem}a{color:#1b5f84}
</style>"""
    mathjax = """<script>MathJax={tex:{inlineMath:[['$','$'],['\\(','\\)']]},svg:{fontCache:'global'}};</script><script id=\"MathJax-script\" async src=\"https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js\"></script>"""
    (OUT / f"{BASE}.html").write_text(html.replace("</head>", css + mathjax + "</head>", 1), encoding="utf-8")
    raw_html.unlink(missing_ok=True)

    figures_out = OUT / "figures"
    figures_out.mkdir()
    for image in sorted((ROOT / "figures").glob("*.png")):
        shutil.copy2(image, figures_out / image.name)
    write_asset_register()
    run(["pandoc", "final_paper.tex", "--from=latex", "--to=docx", "-o", str(OUT / f"{BASE}.docx")])

    manifest = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file():
            manifest.append({"file": str(path.relative_to(OUT)), "bytes": path.stat().st_size})
    (OUT / "publication_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
