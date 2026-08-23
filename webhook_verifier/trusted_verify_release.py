#!/usr/bin/env python3
"""Read-only verifier for a checked-out Gutenberg release tree.

Deploy this file from an immutable reviewed image or tag. It does not import or
execute code from the checkout it verifies; it reads the declared JSONL and JSON
records directly.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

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
EXPECTED_COMPANIONS = {
    "ai_communication": 1000,
    "amalgamated": 1000,
    "plain_english": 1000,
    "source_critical": 1000,
    "ste": 272,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Repository tree to verify.")
    parser.add_argument("--output", type=Path, required=True, help="Destination JSON report.")
    args = parser.parse_args()
    root = args.root.resolve()
    scores_file = root / "data" / "scores" / "reader_processability_scores_5272.jsonl"
    rows = [json.loads(line) for line in scores_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    counts = Counter(row["variant"] for row in rows)
    values: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        values[row["variant"]].append(float(row["aggregate"]))
    means = {variant: round(sum(values[variant]) / len(values[variant]), 2) for variant in EXPECTED_COUNTS}
    first = json.loads((root / "data" / "refinement_loops" / "first_set" / "analysis" / "convergence_summary.json").read_text(encoding="utf-8"))
    second = json.loads((root / "data" / "refinement_loops" / "second_set" / "analysis" / "before_after_summary.json").read_text(encoding="utf-8"))
    companions = {
        directory.name: sum(1 for _ in directory.glob("*.md"))
        for directory in (root / "data" / "companions").iterdir() if directory.is_dir()
    }
    checks = {
        "core_row_count_5272": len(rows) == 5272,
        "core_variant_counts": dict(counts) == EXPECTED_COUNTS,
        "rounded_core_variant_means": means == EXPECTED_MEANS,
        "first_loop_accepted_178": first.get("accepted_total") == 178,
        "first_loop_stop_rule": first.get("stop_reason") == "acceptance rate below 2%",
        "second_loop_accepted_10": second.get("second_loop_accepted") == 10,
        "second_loop_final_mean_3_9384": second.get("after_second_loop_exact") == 3.9384,
        "companion_family_counts": companions == EXPECTED_COMPANIONS,
    }
    report = {
        "status": "pass" if all(checks.values()) else "fail",
        "checks": checks,
        "variant_counts": dict(counts),
        "rounded_variant_means": means,
        "companion_counts": companions,
        "loop_trajectory": {"before_first_loop": 3.9190, "after_first_loop_exact": 3.9376, "after_second_loop_exact": second.get("after_second_loop_exact")},
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
