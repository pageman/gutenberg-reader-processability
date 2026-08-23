#!/usr/bin/env python3
"""Check companion completeness and source-link preservation before amalgamation."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
INPUT = ROOT / 'variants_initial.jsonl'
OUT = ROOT / 'initial_variant_quality.json'

rows = [json.loads(line) for line in INPUT.read_text(encoding='utf-8').splitlines() if line.strip()]
issues = []
for row in rows:
    text = row.get('companion', '')
    words = len(re.findall(r"[A-Za-z][A-Za-z'’-]*", text))
    if words < 300 or words > 850:
        issues.append({'gutenberg_id': row['gutenberg_id'], 'variant': row['variant'], 'issue': 'word_count', 'value': words})
    if 'gutenberg.org/ebooks/' not in text:
        issues.append({'gutenberg_id': row['gutenberg_id'], 'variant': row['variant'], 'issue': 'missing_canonical_url'})
    if not row.get('source_limits_acknowledged'):
        issues.append({'gutenberg_id': row['gutenberg_id'], 'variant': row['variant'], 'issue': 'limit_not_acknowledged'})

summary = {'rows': len(rows), 'by_variant': Counter(row['variant'] for row in rows), 'issue_count': len(issues), 'issues': issues}
OUT.write_text(json.dumps(summary, indent=2, default=dict), encoding='utf-8')
print(json.dumps({k: v for k, v in summary.items() if k != 'issues'}, indent=2, default=dict))
