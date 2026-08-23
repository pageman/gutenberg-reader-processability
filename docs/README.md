# Gutenberg Reader-Processability Experiment: Repository Release v1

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

Read `docs/RIGHTS_AND_PROVENANCE.md` before reusing or redistributing the companion files. The repository's original code, documentation, generated companion artifacts, score records, and release packaging are available under the MIT License. Full Project Gutenberg source texts are not redistributed, and the repository does not make a global copyright determination for third-party material.
