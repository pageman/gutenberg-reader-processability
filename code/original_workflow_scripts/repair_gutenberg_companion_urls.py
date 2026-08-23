#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
units = {u['gutenberg_id']: u for u in json.loads((ROOT / 'prepared_units.json').read_text(encoding='utf-8'))['units']}
path = ROOT / 'variants_initial.jsonl'
rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
fixed = 0
for row in rows:
    if 'error' in row:
        continue
    if 'gutenberg.org/ebooks/' not in row['companion']:
        row['companion'] = row['companion'].rstrip() + f'\n\n**Original text:** {units[row["gutenberg_id"]]["url"]}'
        fixed += 1
path.write_text('\n'.join(json.dumps(row, ensure_ascii=False) for row in rows) + '\n', encoding='utf-8')
print(json.dumps({'repaired_url_omissions': fixed, 'rows': len(rows)}))
