#!/usr/bin/env python3
import json
import shutil
from pathlib import Path
import markdown

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
ANALYSIS = ROOT / 'analysis'
REPORT = ANALYSIS / 'gutenberg_100_reader_processability_experiment.md'
HTML = ANALYSIS / 'gutenberg_100_reader_processability_experiment.html'
EXPORT = ANALYSIS / 'export'
EXPORT.mkdir(exist_ok=True)

body = markdown.markdown(REPORT.read_text(encoding='utf-8'), extensions=['tables', 'fenced_code', 'toc'])
css = '''
body { font-family: Georgia, 'Times New Roman', serif; max-width: 1050px; margin: 40px auto; padding: 0 32px; color: #17212b; line-height: 1.55; }
h1,h2,h3 { font-family: Arial, sans-serif; color: #12314a; line-height: 1.18; } h1 { font-size: 32px; border-bottom: 4px solid #2f855a; padding-bottom: 12px; }
h2 { margin-top: 36px; border-bottom: 1px solid #ccd5df; padding-bottom: 7px; }
table { width: 100%; border-collapse: collapse; margin: 18px 0; font-size: 13px; } th { background: #12314a; color: white; } th,td { border: 1px solid #cad3dc; padding: 8px; vertical-align: top; } tr:nth-child(even) { background: #f4f7f9; }
img { max-width: 100%; height: auto; border: 1px solid #cdd7df; margin: 12px 0; } blockquote { border-left: 4px solid #2f855a; padding-left: 16px; color: #415163; }
code { background: #f1f4f6; padding: 2px 4px; } a { color: #12698f; }
'''
HTML.write_text(f'<!doctype html><html><head><meta charset="utf-8"><title>Gutenberg 100-Work Reader-Processability Experiment</title><style>{css}</style></head><body>{body}</body></html>', encoding='utf-8')

manifest_files = [
    'gutenberg_100_reader_processability_experiment.md', 'gutenberg_100_reader_processability_experiment.html',
    'all_work_variant_comparison.png', 'criterion_family_heatmap.png', 'variant_summary.csv',
    'family_variant_summary.csv', 'per_work_variant_summary.csv', 'individual_dimension_scores.csv',
    'comparability_summary.json', 'intermediate_version_manifest.json', 'independent_verification.json'
]
extra = ['gutenberg_100_experiment_protocol.md', 'gutenberg_access_sources.md', 'source_gap_resolution.json', 'retrieval_log.json', 'experiment_corpus.csv', 'prepared_units.json', 'initial_variant_quality.json', 'variants_initial.jsonl', 'variants_amalgamated.jsonl', 'reader_processability_scores_deterministic.jsonl']
files = []
for name in manifest_files:
    p = ANALYSIS / name
    if p.exists(): files.append({'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size})
for name in extra:
    p = ROOT / name
    if p.exists(): files.append({'path': str(p.relative_to(ROOT)), 'bytes': p.stat().st_size})
files.append({'path': 'intermediate_versions/', 'count': len(list((ROOT / 'intermediate_versions').rglob('*.md'))), 'note': 'Standalone original-excerpt and eligible companion artifacts; raw full source cache excluded.'})
(ANALYSIS / 'delivery_manifest.json').write_text(json.dumps({'files': files, 'raw_source_cache_excluded': True}, indent=2), encoding='utf-8')
print(json.dumps({'html': str(HTML), 'manifest_files': len(files)}, indent=2))
