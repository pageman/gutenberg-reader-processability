# Reproduction and Audit Guide

1. Run `python code/verify_release.py` from the repository root. The script uses only release-relative paths and standard-library modules.
2. Inspect `data/scores/reader_processability_scores_5272.jsonl`. It is the authoritative frozen 5,272-core-artifact score record.
3. Compare the computed variant counts and means against `data/scores/fifth_pass_summary.json` and `verification/fifth_pass_analysis/expanded_summary.json`.
4. Inspect `data/refinement_loops/first_set/analysis/convergence_summary.json` and `data/refinement_loops/second_set/analysis/before_after_summary.json` for the 3.9190 → 3.9376 → 3.9384 trajectory.
5. Review the independent verification JSON files in `verification/` before interpreting accepted refinements as structurally valid under the experiment's declared proxy.
6. Use `docs/SHA256SUMS.txt` and `docs/release_manifest.json` to check copied-file identity and layout.

The historical scripts in `code/original_workflow_scripts/` are preserved for provenance. They may require an environment matching the original workspace, access to public Project Gutenberg source records, and any generation dependencies used at the time of artifact creation. A re-run is not expected to reproduce identical generative prose. The frozen artifact release is the primary reproducibility object.
