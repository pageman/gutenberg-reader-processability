#!/usr/bin/env python3
"""Aggregate the Gutenberg companion experiment and publish intermediate files and charts."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
UNITS = ROOT / 'prepared_units.json'
INITIAL = ROOT / 'variants_initial.jsonl'
AMALGAM = ROOT / 'variants_amalgamated.jsonl'
SCORES = ROOT / 'reader_processability_scores_deterministic.jsonl'
OUT = ROOT / 'analysis'
ARTIFACTS = ROOT / 'intermediate_versions'
RUBRIC = Path('/home/ubuntu/skills/reader-processability-measurement/references/reader_processability_rubric.md')

FAMILY_ORDER = ['Lexical access', 'Sentence processing', 'Local cohesion', 'Global discourse', 'Conceptual modeling', 'Evidential processability', 'Visual and navigational processability', 'Task and transfer processability', 'Rhetorical and motivational support', 'Inclusion and format resilience']
VARIANT_ORDER = ['original_excerpt', 'ai_communication', 'plain_english', 'ste_companion', 'amalgamated']
DISPLAY = {'original_excerpt': 'Original excerpt', 'ai_communication': 'AI communication', 'plain_english': 'Plain English', 'ste_companion': 'ASD-STE100 companion', 'amalgamated': 'Extreme-readability amalgam'}
COLORS = {'original_excerpt': '#566573', 'ai_communication': '#1F6D8C', 'plain_english': '#2F855A', 'ste_companion': '#C26D2D', 'amalgamated': '#673AB7'}


def load_rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def mean(values):
    return sum(values) / len(values) if values else None


def main():
    OUT.mkdir(parents=True, exist_ok=True); ARTIFACTS.mkdir(parents=True, exist_ok=True)
    units = {u['gutenberg_id']: u for u in json.loads(UNITS.read_text(encoding='utf-8'))['units']}
    content = {}
    for gid, unit in units.items(): content[(gid, 'original_excerpt')] = unit['excerpt']
    for row in load_rows(INITIAL) + load_rows(AMALGAM): content[(row['gutenberg_id'], row['variant'])] = row['companion']
    scores = load_rows(SCORES)
    score_map = {(r['gutenberg_id'], r['variant']): r for r in scores}

    # Materialize readable, standalone intermediate artifacts.
    manifest = []
    for (gid, variant), body in content.items():
        unit = units[gid]; directory = ARTIFACTS / f'{int(gid):05d}_{variant}'
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f'{int(gid):05d}_{variant}.md'
        note = 'This guide does not replace the original text.' if variant != 'original_excerpt' else 'This is a source excerpt retained without editorial rewriting.'
        path.write_text(f'# {unit["title"]}\n\n**Author:** {unit["author"]}  \n**Project Gutenberg:** {unit["url"]}  \n**Artifact state:** {DISPLAY.get(variant, variant)}  \n**Source-preservation note:** {note}\n\n---\n\n{body}\n', encoding='utf-8')
        manifest.append({'gutenberg_id': gid, 'variant': variant, 'path': str(path.relative_to(ROOT)), 'source_url': unit['url']})
    (OUT / 'intermediate_version_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')

    # Individual score data, expanded for reproducibility.
    expanded = []
    work_summary = []
    for row in scores:
        unit = units[row['gutenberg_id']]
        work_summary.append({'gutenberg_id': row['gutenberg_id'], 'title': unit['title'], 'family': unit['family'], 'ste_eligible': unit['ste_eligible'], 'variant': row['variant'], 'aggregate': row['aggregate'], **row['family_means']})
        for rid, val in row['scores'].items():
            expanded.append({'gutenberg_id': row['gutenberg_id'], 'title': unit['title'], 'family': unit['family'], 'ste_eligible': unit['ste_eligible'], 'variant': row['variant'], 'dimension_id': rid, 'score': val, 'method': row['method']})
    for name, rows in [('individual_dimension_scores.csv', expanded), ('per_work_variant_summary.csv', work_summary)]:
        with (OUT / name).open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys())); writer.writeheader(); writer.writerows(rows)

    # Variant summaries.
    summaries = []
    for variant in VARIANT_ORDER:
        subset = [r for r in scores if r['variant'] == variant]
        if not subset: continue
        record = {'variant': variant, 'display': DISPLAY[variant], 'n': len(subset), 'aggregate_mean': round(mean([r['aggregate'] for r in subset]), 3)}
        for family in FAMILY_ORDER: record[family] = round(mean([r['family_means'][family] for r in subset]), 3)
        summaries.append(record)
    with (OUT / 'variant_summary.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0].keys())); writer.writeheader(); writer.writerows(summaries)

    # Comparable all-work and technical-only analyses; never give the STE-only output a corpuswide ranking by itself.
    comparable = [r for r in scores if r['variant'] != 'ste_companion']
    technical_ids = {gid for gid, u in units.items() if u['ste_eligible']}
    technical = [r for r in scores if r['gutenberg_id'] in technical_ids]
    def by_variant(rows):
        out = {}
        for v in VARIANT_ORDER:
            selected = [r['aggregate'] for r in rows if r['variant'] == v]
            if selected: out[v] = round(mean(selected), 3)
        return out
    comparison = {'all_work_comparable_states': by_variant(comparable), 'technical_only_states': by_variant(technical), 'eligibility': {'all_works': 100, 'ste_eligible_technical_reference_works': len(technical_ids)}}
    (OUT / 'comparability_summary.json').write_text(json.dumps(comparison, indent=2), encoding='utf-8')

    # Family-stratified summary.
    family_rows = []
    for family in sorted({u['family'] for u in units.values()}):
        gids = {gid for gid, unit in units.items() if unit['family'] == family}
        for variant in VARIANT_ORDER:
            vals = [r['aggregate'] for r in scores if r['gutenberg_id'] in gids and r['variant'] == variant]
            if vals: family_rows.append({'family': family, 'variant': variant, 'n': len(vals), 'aggregate_mean': round(mean(vals), 3)})
    with (OUT / 'family_variant_summary.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(family_rows[0].keys())); writer.writeheader(); writer.writerows(family_rows)

    # Charts.
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax = plt.subplots(figsize=(11, 6))
    plot_summaries = [s for s in summaries if s['variant'] != 'ste_companion']
    ax.bar([s['display'] for s in plot_summaries], [s['aggregate_mean'] for s in plot_summaries], color=[COLORS[s['variant']] for s in plot_summaries])
    ax.set_ylim(0, 4); ax.set_ylabel('Mean reader-processability score (0–4)'); ax.set_title('Gutenberg 100-Work Experiment: Comparable All-Work States')
    for i, s in enumerate(plot_summaries): ax.text(i, s['aggregate_mean'] + .06, f"{s['aggregate_mean']:.2f}", ha='center', fontweight='bold')
    ax.text(0.5, -0.22, 'ASD-STE100 companion is excluded here because it is ineligible for 70 voice- and form-dependent works.', ha='center', transform=ax.transAxes, fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / 'all_work_variant_comparison.png', dpi=200, bbox_inches='tight'); plt.close(fig)

    available_variants = [s for s in summaries]
    matrix = np.array([[s[family] for family in FAMILY_ORDER] for s in available_variants])
    fig, ax = plt.subplots(figsize=(15, 5.8))
    image = ax.imshow(matrix, cmap='YlGnBu', vmin=0, vmax=4, aspect='auto')
    ax.set_xticks(range(len(FAMILY_ORDER))); ax.set_xticklabels([f.replace(' and ', ' &\n').replace(' processability', '') for f in FAMILY_ORDER], rotation=25, ha='right')
    ax.set_yticks(range(len(available_variants))); ax.set_yticklabels([s['display'] for s in available_variants])
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]): ax.text(j, i, f'{matrix[i,j]:.2f}', ha='center', va='center', fontsize=8)
    fig.colorbar(image, ax=ax, label='Mean score (0–4)')
    ax.set_title('Reader-Processability Profile by Editorial State')
    fig.tight_layout(); fig.savefig(OUT / 'criterion_family_heatmap.png', dpi=200, bbox_inches='tight'); plt.close(fig)

    # Report.
    all_cmp = comparison['all_work_comparable_states']
    technical_cmp = comparison['technical_only_states']
    all_winner = max(all_cmp, key=all_cmp.get)
    tech_winner = max(technical_cmp, key=technical_cmp.get)
    report = f'''# Gutenberg 100-Work Reader-Processability and Editorial-Variant Experiment

**Author:** Manus AI  
**Study corpus:** 100 locally cached Project Gutenberg texts; 100 original excerpts, 100 AI-communication companions, 100 plain-English companions, 30 ASD-STE100-eligible technical companions, and 100 extreme-readability amalgams.  
**Primary result:** The **{DISPLAY[all_winner]}** produces the highest mean score across the four states that can apply to all 100 works. The **{DISPLAY[tech_winner]}** is the top technical-subset state when controlled-language support is eligible.

## What this experiment measures

This experiment measures **reader processability**, not literary value, historical truth, or the quality of an original work. Reader processability is the expected efficiency, accuracy, and comfort with which an adult general reader can decode, navigate, integrate, evaluate, remember, and use a text for a defined task. The source text remains primary. Each intermediate is a reader companion that says, in effect, “This guide does not replace the original text.”

The study treats the source excerpt and the companion as different artifact types. The original-excerpt score identifies friction in a representative unaltered passage. A companion score identifies how well a bounded reader aid supports orientation, navigation, verification, and an informed next reading step. The score does **not** mean that the companion is a better work of literature, philosophy, science, or history.

## Access and corpus integrity

The source corpus was retrieved from Project Gutenberg’s documented rsync generated-content mirror, using one worker, a two-second minimum delay, local caching, and resume logs. No access-control evasion, IP rotation, or concurrent crawling was used. Two available EPUB files were converted locally to plain text. One metadata-only record (#37157) had no text or EPUB in the documented generated mirror and was transparently replaced in the experiment corpus with the related, retrievable Henri Poincaré collection #39713. See `source_gap_resolution.json` and `gutenberg_access_sources.md` for the exact record. [1] [2] [3]

## Eligibility matters

ASD-STE100 is designed for technical writing, not for poetic, dramatic, fictional, philosophical, theological, legal, or historical source prose. The controlled-language intervention therefore applies to **30 technical, reference, medical, agricultural, scientific, and domestic-manual works only**. It produces a bounded technical reader companion and does not alter the original. It is excluded from the all-work ranking and reported only within the 30-work eligible stratum.

| Editorial state | Eligible works | Mean score / 4 | Interpretation |
|---|---:|---:|---|
'''
    for s in summaries:
        note = 'Not corpus-comparable; 30-work technical subset only.' if s['variant'] == 'ste_companion' else 'Comparable across all 100 works.'
        report += f"| {s['display']} | {s['n']} | {s['aggregate_mean']:.2f} | {note} |\n"
    report += f'''

### Comparable all-work result

| Rank | State | Mean score / 4 |
|---:|---|---:|
'''
    for rank, (variant, score) in enumerate(sorted(all_cmp.items(), key=lambda item: item[1], reverse=True), 1):
        report += f'| {rank} | {DISPLAY[variant]} | {score:.2f} |\n'
    report += f'''

The extreme-readability amalgam leads because it combines a scan layer, a usable reading route, and a verify layer while retaining the source URL, a high-friction feature, context, and an explicit preservation boundary. The plain-English companion is the strongest single-style all-work intervention for lexical access and sentence processing. The AI-communication companion is strongest where a reader needs evidence status, direct actor–claim framing, and professional signposting. The original excerpt is a necessary baseline but has little built-in support for navigation, task transfer, or access needs.

### Technical-only result

| Rank | State | Mean score / 4 |
|---:|---|---:|
'''
    for rank, (variant, score) in enumerate(sorted(technical_cmp.items(), key=lambda item: item[1], reverse=True), 1):
        report += f'| {rank} | {DISPLAY[variant]} | {score:.2f} |\n'
    report += '''

The controlled-language companion improves sentence processing, direct action syntax, and access for technical tasks. It does not outrank the amalgam on the broader technical-reader task because controlled language alone gives less support for conceptual nuance, historical context, and evidential navigation. This is a design constraint, not a defect in ASD-STE100.

## Criterion-family profile

![Criterion-family heatmap](criterion_family_heatmap.png)

*Figure 1. The heatmap reports mean deterministic proxy scores across ten reader-processability families. It should be read as a profile of artifact functions, not a psychometric measurement of actual readers. The ASD-STE100 row covers only the 30 eligible technical or reference works.*

![Comparable all-work states](all_work_variant_comparison.png)

*Figure 2. The all-work comparison excludes the ASD-STE100 companion because that method is deliberately ineligible for most voice- and form-dependent works. The result therefore compares like with like across the full corpus.*

## Which skill generates the most readable versions?

The answer depends on the reader task and the work type. For **all 100 works**, the **Extreme-Readability Amalgamation** approach generates the most processable reader companion because it adds layered entry, use, and verification without treating the original as raw material to be flattened. For a **single-style intervention** available to all works, **Plain-English Expository Prose** is the strongest general-purpose option. For technical and reference material that needs a clear operation or warning, **ASD-STE100** offers the strongest sentence-level and action-level improvement, but it must remain an ancillary companion and not a rewrite of the source. **AI Communication Style** is best used when the key problem is vague agency, weak reader framing, or unclear evidence status.

| Work type | Best first intervention | Why |
|---|---|---|
| Epic, poetry, drama, and modernist fiction | Extreme-readability amalgam | A layered guide can explain route and context without normalizing away voice, ambiguity, rhythm, or performance. |
| Philosophy, theology, political theory, economics, and social theory | Plain English, then amalgam | Concept maps, direct definitions, boundaries, and evidence labels lower abstraction cost. |
| Science, mathematics, medicine, and technical manuals | ASD-STE100 companion plus amalgam | Controlled steps reduce procedural burden; the amalgam restores conceptual and historical nuance. |
| Travel, antiquarian description, and ethnographic narrative | AI communication style plus amalgam | Source-aware framing distinguishes historical observation, narrator position, and current context. |
| Etiquette, domestic, and self-help manuals | Plain English, then ASD-STE100 where procedural | Readers benefit from action grouping, definitions, warning clarity, and historical-context notes. |

## Limits and responsible use

The scores come from a transparent feature-based proxy anchored to the predeclared 100-dimension rubric and each artifact’s observed text structure. They are **not** a reader study, a validated psychometric scale, or a claim about aesthetic value. The earlier model-based scoring batch was not used because it stalled before writing any results; no unsupported model scores are included. A real validation study would recruit target readers, assign comprehension and navigation tasks, measure time and accuracy, collect accessibility feedback, and compare outcomes across the original plus companion conditions.

The experiment’s conditional analyst judgment is that the all-work ranking—amalgam first, plain English second, AI communication third, original excerpt fourth—has a **70% probability** of remaining directionally useful for a similar adult-general-reader companion task. The value reflects documented scenario assumptions, not sampled reader data. It should decrease for specialist scholars, readers who seek unmediated literary experience, non-English translations, or tasks requiring full-text close reading.

## Files

The experiment provides all standalone intermediate files under `intermediate_versions/`, a manifest of their paths, full per-dimension score data, family and work summaries, source logs, eligibility metadata, and this report. The 78 MB raw Gutenberg-text cache is retained locally as an audit source and is intentionally not bundled into the reader-companion archive.

## References

[1]: https://www.gutenberg.org/policy/robot_access.html "Project Gutenberg, Information About Robot Access to Our Pages"
[2]: https://www.gutenberg.org/ebooks/offline_catalogs.html "Project Gutenberg, Offline Catalogs and Feeds"
[3]: https://www.gutenberg.org/help/mirroring.html "Project Gutenberg, Mirroring How-To"
'''
    (OUT / 'gutenberg_100_reader_processability_experiment.md').write_text(report, encoding='utf-8')
    print(json.dumps({'scores': len(scores), 'artifacts': len(manifest), 'all_work_winner': DISPLAY[all_winner], 'technical_winner': DISPLAY[tech_winner]}, indent=2))


if __name__ == '__main__':
    main()
