#!/usr/bin/env python3
import json
import re
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
units = {u['gutenberg_id']: u for u in json.loads((ROOT / 'prepared_units.json').read_text(encoding='utf-8'))['units']}
initial = [json.loads(x) for x in (ROOT / 'variants_initial.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
amalgam = [json.loads(x) for x in (ROOT / 'variants_amalgamated.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
scores = [json.loads(x) for x in (ROOT / 'reader_processability_scores_deterministic.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
log = json.loads((ROOT / 'retrieval_log.json').read_text(encoding='utf-8'))

errors = []
counts = Counter(r['variant'] for r in initial + amalgam)
if len(units) != 100: errors.append(f'unit_count={len(units)}')
if counts != Counter({'ai_communication': 100, 'plain_english': 100, 'ste_companion': 30, 'amalgamated': 100}): errors.append(f'variant_counts={dict(counts)}')
if len(scores) != 430: errors.append(f'score_rows={len(scores)}')
if log.get('summary', {}).get('available_local') != 100 or log.get('summary', {}).get('failed') != 0: errors.append('retrieval_summary_not_complete')
for row in initial:
    if 'gutenberg.org/ebooks/' not in row.get('companion',''): errors.append(f'missing_url:{row["gutenberg_id"]}:{row["variant"]}')
    if not row.get('source_limits_acknowledged'): errors.append(f'limit_ack:{row["gutenberg_id"]}:{row["variant"]}')
    if row['variant'] == 'ste_companion' and not units[row['gutenberg_id']]['ste_eligible']: errors.append(f'ineligible_ste:{row["gutenberg_id"]}')
for row in amalgam:
    text = row.get('companion','').lower()
    if not all(token in text for token in ('scan', 'use', 'verify')): errors.append(f'missing_layers:{row["gutenberg_id"]}')
    if 'does not replace the original text' not in text: errors.append(f'missing_preserve_statement:{row["gutenberg_id"]}')
for row in scores:
    vals = list(row['scores'].values())
    if len(vals) != 100 or any(not isinstance(v, int) or not 0 <= v <= 4 for v in vals): errors.append(f'bad_scores:{row["gutenberg_id"]}:{row["variant"]}')
    calculated = round(sum(vals) / 100, 3)
    if calculated != row['aggregate']: errors.append(f'aggregate_mismatch:{row["gutenberg_id"]}:{row["variant"]}')

result = {'passed': not errors, 'errors': errors[:100], 'checks': {'units': len(units), 'source_texts': len(list((ROOT / 'source_texts').glob('pg*.txt'))), 'initial_variants': len(initial), 'amalgams': len(amalgam), 'score_rows': len(scores), 'ste_eligible': sum(u['ste_eligible'] for u in units.values())}}
(ROOT / 'analysis' / 'independent_verification.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps(result, indent=2))
