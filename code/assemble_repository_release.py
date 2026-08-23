#!/usr/bin/env python3
"""Build a repository-ready release for the Gutenberg reader-processability experiment."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

WORK = Path("/home/ubuntu/work_stage_intelligence")
GAUNTLET = WORK / "gutenberg_1000_gauntlet"
PAPER = WORK / "gutenberg_final_paper"
RELEASE = WORK / "gutenberg_reader_processability_repository_release_v1"


def copy_file(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def copy_tree(source: Path, destination: Path) -> None:
    shutil.copytree(source, destination, dirs_exist_ok=True)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_docs() -> None:
    readme = """# Gutenberg Reader-Processability Experiment: Repository Release v1

## Purpose

This release is the repository-ready evidence package for **Source-Preserving Reader Companions and Bounded Refinement: A 1,000-Work Gutenberg Benchmark**. It implements the paper's data-availability statement by preserving the corpus manifest, bounded original units, intermediate companions, deterministic score records, verification outputs, protocols, scripts, figures, and publication materials.

The release contains **5,272 scored core artifacts**: 1,000 original high-friction units, 1,000 AI-communication companions, 1,000 plain-English companions, 1,000 Reader-Context and Source-Critical companions, 272 eligibility-limited controlled-language companions, and 1,000 extreme-readability amalgams. It also contains **3,000 evaluated refinement-loop candidate records**, of which 188 achieved strict positive deterministic-proxy gains. The release distinguishes these evaluated candidates from the 5,272 core-artifact states.

## Important interpretation boundary

All scores are deterministic feature-and-structure proxy outputs. They are not reader-study outcomes, psychometric scale results, evidence of comprehension or reading-speed gains, literary-quality rankings, preservation-of-voice guarantees, universal accessibility claims, or formal ASD-STE100 certification. The bounded loops document saturation of this proxy under their declared rules, not saturation of human-reader outcomes.

## Layout

| Path | Contents | Purpose |
|---|---|---|
| `data/corpus/` | Corpus manifest, bounded original units, retrieval log, source-fallback record, and summaries | Work identity and provenance |
| `data/companions/` | 4,272 reader companions in five release families | Direct artifact inspection |
| `data/scores/` | Authoritative core JSONL scores and aggregate summaries | R01--R100, family, aggregate, feature, and evidence-note audit |
| `data/refinement_loops/` | Both bounded-loop candidate sets, summaries, and state records | Acceptance, rejection, positive-delta, and stopping-rule audit |
| `verification/` | Core, fifth-pass, and loop verification outputs and visual checks | Structural and score-alignment audit |
| `protocols/` | Corpus, fifth-pass, and loop protocols | Design and stopping-rule documentation |
| `code/` | Original workflow scripts plus portable release verifier | Method inspection and release-level verification |
| `docs/` | Data dictionary, skills and rubric sources, rights/provenance notice, release manifest, and checksums | Repository orientation and integrity |
| `paper/` | Final manuscript in PDF, DOCX, LaTeX, Markdown, HTML, and TXT, plus figures | Citable research object and rendered figures |

## Quick verification

Run the portable verifier from the repository root:

```bash
python code/verify_release.py
```

The verifier checks the 5,272 core-score row count and required variant counts, confirms the declared score summaries, checks the bounded-loop summaries, and confirms the expected companion-family counts. `docs/SHA256SUMS.txt` can be used to inspect release-file integrity.

## Reproduction scope

The release is designed for **artifact inspection and deterministic audit**. The original scripts are preserved under `code/original_workflow_scripts/`; some retain their historical workstation paths or require access to the Project Gutenberg mirror and a compatible local environment. The portable verifier operates only on release-relative paths. The release does not redistribute full Project Gutenberg source texts; use each record's canonical identifier and URL to obtain the source directly.

## Rights and provenance

Read `docs/RIGHTS_AND_PROVENANCE.md` before reusing or redistributing the companion files. This package does not grant legal advice or represent a global copyright determination. Repository maintainers should choose a repository license and confirm their intended reuse conditions before publication.
"""
    dictionary = """# Data Dictionary

## Corpus manifest: `data/corpus/gauntlet_1000_corpus.csv`

| Field | Meaning |
|---|---|
| `corpus_segment` | Corpus-construction segment or provenance label. |
| `family` | High-friction work family used for stratified coverage. |
| `title`, `author`, `gutenberg_id`, `url` | Canonical work identity and source route. |
| `language`, `subjects`, `locc`, `bookshelves` | Catalog metadata. |
| `friction_type`, `rationale` | Declared reader-friction and inclusion rationale. |
| `adaptation_limit` | Boundary for a source-preserving companion. |
| `priority`, `catalog_source`, `availability_status` | Selection, acquisition, and replacement status. |

## Core score record: `data/scores/reader_processability_scores_5272.jsonl`

Each JSONL line represents one scored core artifact. The record includes work identity (`gutenberg_id`, `title`, `family`, `ste_eligible`), `variant`, scoring `method`, aggregate score, ten `family_means`, the complete `scores` map for `R01`--`R100`, extracted `features`, and an `evidence_note`. Valid core variants are `original_excerpt`, `ai_communication`, `plain_english`, `source_critical`, `ste_companion`, and `amalgamated`.

## Companion directories

| Directory | Count | Meaning |
|---|---:|---|
| `data/companions/ai_communication/` | 1,000 | Direct AI-communication reader companions. |
| `data/companions/plain_english/` | 1,000 | Plain-English expository reader companions. |
| `data/companions/source_critical/` | 1,000 | Reader-Context and Source-Critical companions. |
| `data/companions/ste/` | 272 | Eligibility-limited technical/reference controlled-language companions. |
| `data/companions/amalgamated/` | 1,000 | Layered Scan--Use--Verify amalgams. |

## Refinement-loop records

The first set comprises two 1,000-candidate rounds; the second set comprises one 1,000-candidate round. Summaries and independent verification files report final-round acceptance rates, structural failures, accepted artifacts, parent means, and early-stop decisions. A candidate is accepted only if its declared structural conditions hold and its deterministic proxy score is strictly greater than its parent score.
"""
    rights = """# Rights and Provenance Notice

This repository release contains experiment metadata, generated reader companions, deterministic score records, verification files, figures, and code. It intentionally does not redistribute the full texts of the Project Gutenberg works. Each corpus record preserves a canonical Gutenberg identifier and source URL.

Project Gutenberg catalog availability and a work's status in a given jurisdiction do not constitute a global legal determination. The release's companion artifacts are documented as source-linked, non-replacement aids. Repository users must preserve source links, non-replacement statements, adaptation limits, and controlled-language eligibility labels when reusing these materials.

No repository license is asserted by this release builder. The repository maintainer should select an appropriate license for their own code and generated materials, and should confirm the suitability of any publication or reuse in their jurisdiction. This notice is informational and is not legal advice.
"""
    reproduction = """# Reproduction and Audit Guide

1. Run `python code/verify_release.py` from the repository root. The script uses only release-relative paths and standard-library modules.
2. Inspect `data/scores/reader_processability_scores_5272.jsonl`. It is the authoritative frozen 5,272-core-artifact score record.
3. Compare the computed variant counts and means against `data/scores/fifth_pass_summary.json` and `verification/fifth_pass_analysis/expanded_summary.json`.
4. Inspect `data/refinement_loops/first_set/analysis/convergence_summary.json` and `data/refinement_loops/second_set/analysis/before_after_summary.json` for the 3.9190 → 3.9376 → 3.9384 trajectory.
5. Review the independent verification JSON files in `verification/` before interpreting accepted refinements as structurally valid under the experiment's declared proxy.
6. Use `docs/SHA256SUMS.txt` and `docs/release_manifest.json` to check copied-file identity and layout.

The historical scripts in `code/original_workflow_scripts/` are preserved for provenance. They may require an environment matching the original workspace, access to public Project Gutenberg source records, and any generation dependencies used at the time of artifact creation. A re-run is not expected to reproduce identical generative prose. The frozen artifact release is the primary reproducibility object.
"""
    docs = RELEASE / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "README.md").write_text(readme, encoding="utf-8")
    (docs / "DATA_DICTIONARY.md").write_text(dictionary, encoding="utf-8")
    (docs / "RIGHTS_AND_PROVENANCE.md").write_text(rights, encoding="utf-8")
    (docs / "REPRODUCTION.md").write_text(reproduction, encoding="utf-8")


def build_release() -> None:
    if RELEASE.exists():
        shutil.rmtree(RELEASE)
    RELEASE.mkdir()

    corpus = RELEASE / "data" / "corpus"
    corpus.mkdir(parents=True)
    for name in ["gauntlet_1000_corpus.csv", "retrieval_log.json", "source_fallback_resolution.json", "source_critical_summary.json"]:
        copy_file(GAUNTLET / name, corpus / name)
    copy_tree(GAUNTLET / "baseline", corpus / "baseline")

    copy_tree(GAUNTLET / "intermediates", RELEASE / "data" / "companions")
    copy_tree(GAUNTLET / "scores", RELEASE / "data" / "scores")
    copy_tree(GAUNTLET / "improvement_loop", RELEASE / "data" / "refinement_loops" / "first_set")
    copy_tree(GAUNTLET / "second_improvement_loop", RELEASE / "data" / "refinement_loops" / "second_set")

    verification = RELEASE / "verification"
    verification.mkdir()
    for name in ["independent_verification.json", "fifth_pass_independent_verification.json"]:
        copy_file(GAUNTLET / name, verification / name)
    copy_tree(GAUNTLET / "fifth_pass_analysis", verification / "fifth_pass_analysis")
    copy_file(GAUNTLET / "improvement_loop" / "analysis" / "independent_loop_verification.json", verification / "independent_loop_verification.json")
    copy_file(GAUNTLET / "second_improvement_loop" / "analysis" / "independent_second_loop_verification.json", verification / "independent_second_loop_verification.json")

    protocols = RELEASE / "protocols"
    protocols.mkdir()
    for name in [
        "gutenberg_1000_gauntlet_protocol.md",
        "gutenberg_1000_fifth_pass_protocol.md",
        "gutenberg_1000_improvement_loop_protocol.md",
        "gutenberg_1000_second_loop_todo.md",
    ]:
        copy_file(WORK / name, protocols / name)

    code = RELEASE / "code"
    original_code = code / "original_workflow_scripts"
    original_code.mkdir(parents=True)
    for source in sorted(WORK.glob("*gutenberg*.py")):
        copy_file(source, original_code / source.name)
    copy_file(PAPER / "publish_final_multiformat.py", code / "publish_final_multiformat.py")
    copy_file(PAPER / "validate_final_paper_package.py", code / "validate_final_paper_package.py")
    copy_file(PAPER / "assemble_repository_release.py", code / "assemble_repository_release.py")
    copy_file(PAPER / "verify_repository_release.py", code / "verify_release.py")

    skills = RELEASE / "docs" / "skills"
    for source, target in [
        (Path("/home/ubuntu/skills/ai-communication-style/SKILL.md"), "ai_communication_style.md"),
        (Path("/home/ubuntu/skills/plain-english-expository-prose/SKILL.md"), "plain_english_expository_prose.md"),
        (Path("/home/ubuntu/skills/asd-ste100-converter/SKILL.md"), "asd_ste100_converter.md"),
        (Path("/home/ubuntu/skills/extreme-readability-amalgamation/SKILL.md"), "extreme_readability_amalgamation.md"),
        (Path("/home/ubuntu/skills/reader-processability-measurement/SKILL.md"), "reader_processability_measurement.md"),
        (Path("/home/ubuntu/skills/semantic-compilation-full-stack/SKILL.md"), "semantic_compilation_full_stack.md"),
        (Path("/home/ubuntu/skills/arxiv-api-access/SKILL.md"), "arxiv_api_access.md"),
        (Path("/home/ubuntu/skills/multi-format-paper-publisher/SKILL.md"), "multi_format_paper_publisher.md"),
        (Path("/home/ubuntu/skills/reader-processability-measurement/references/reader_processability_rubric.md"), "reader_processability_rubric.md"),
    ]:
        copy_file(source, skills / target)

    copy_tree(PAPER / "final_outputs", RELEASE / "paper")
    copy_file(PAPER / "final_paper.tex", RELEASE / "paper" / "final_paper_master.tex")
    copy_file(PAPER / "final_visual_inspection_notes.md", RELEASE / "paper" / "final_visual_inspection_notes.md")
    copy_file(PAPER / "revised_appendix_visual_inspection_notes.md", RELEASE / "paper" / "revised_appendix_visual_inspection_notes.md")
    write_docs()
    subprocess.run(["python3", "code/verify_release.py"], cwd=RELEASE, check=True)

    manifest = []
    sums = []
    for path in sorted(RELEASE.rglob("*")):
        if path.is_file():
            rel = str(path.relative_to(RELEASE))
            digest = sha256(path)
            manifest.append({"path": rel, "bytes": path.stat().st_size, "sha256": digest})
            sums.append(f"{digest}  {rel}")
    (RELEASE / "docs" / "release_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (RELEASE / "docs" / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build_release()
