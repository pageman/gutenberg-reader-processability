#!/usr/bin/env python3
"""Portable, release-relative verification for the Gutenberg artifact package."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCORES = ROOT / "data" / "scores" / "reader_processability_scores_5272.jsonl"
EXPECTED_COUNTS = {
    "original_excerpt": 1000,
    "ai_communication": 1000,
    "plain_english": 1000,
    "source_critical": 1000,
    "ste_companion": 272,
    "amalgamated": 1000,
}
EXPECTED_MEANS = {
    "original_excerpt": 0.94,
    "ai_communication": 2.96,
    "plain_english": 2.97,
    "source_critical": 3.30,
    "ste_companion": 3.22,
    "amalgamated": 3.92,
}


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def main() -> None:
    rows = [json.loads(line) for line in SCORES.read_text(encoding="utf-8").splitlines() if line.strip()]
    counts = Counter(row["variant"] for row in rows)
    values: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        values[row["variant"]].append(float(row["aggregate"]))
    means = {variant: round(mean(values[variant]), 2) for variant in EXPECTED_COUNTS}

    first = json.loads((ROOT / "data" / "refinement_loops" / "first_set" / "analysis" / "convergence_summary.json").read_text(encoding="utf-8"))
    second = json.loads((ROOT / "data" / "refinement_loops" / "second_set" / "analysis" / "before_after_summary.json").read_text(encoding="utf-8"))
    companion_counts = {
        directory.name: sum(1 for _ in directory.glob("*.md"))
        for directory in sorted((ROOT / "data" / "companions").iterdir()) if directory.is_dir()
    }
    checks = {
        "core_row_count_5272": len(rows) == 5272,
        "core_variant_counts": dict(counts) == EXPECTED_COUNTS,
        "rounded_core_variant_means": means == EXPECTED_MEANS,
        "first_loop_accepted_178": first.get("accepted_total") == 178,
        "first_loop_stop_rule": first.get("stop_reason") == "acceptance rate below 2%",
        "second_loop_accepted_10": second.get("second_loop_accepted") == 10,
        "second_loop_final_mean_3_9384": second.get("after_second_loop_exact") == 3.9384,
        "companion_family_counts": companion_counts == {
            "ai_communication": 1000,
            "amalgamated": 1000,
            "plain_english": 1000,
            "source_critical": 1000,
            "ste": 272,
        },
    }
    report = {
        "status": "pass" if all(checks.values()) else "fail",
        "checks": checks,
        "variant_counts": dict(counts),
        "rounded_variant_means": means,
        "companion_counts": companion_counts,
        "loop_trajectory": {
            "before_first_loop": 3.9190,
            "after_first_loop_exact": 3.9376,
            "after_second_loop_exact": second.get("after_second_loop_exact"),
        },
    }
    (ROOT / "docs" / "portable_verification_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
