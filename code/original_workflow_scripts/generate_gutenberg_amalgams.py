#!/usr/bin/env python3
"""Generate evidence-preserving extreme-readability reader companions."""
import concurrent.futures as cf
import json
import time
from pathlib import Path

from openai import OpenAI

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
UNITS = ROOT / 'prepared_units.json'
INITIAL = ROOT / 'variants_initial.jsonl'
OUT = ROOT / 'variants_amalgamated.jsonl'
MODEL = 'gpt-5-mini'

SCHEMA = {
    'type': 'json_schema', 'json_schema': {'name': 'amalgamated_reader_companion', 'strict': True,
        'schema': {'type': 'object', 'properties': {
            'companion': {'type': 'string'}, 'preservation_note': {'type': 'string'},
            'source_limits_acknowledged': {'type': 'boolean'}},
            'required': ['companion', 'preservation_note', 'source_limits_acknowledged'], 'additionalProperties': False}}
}


def make_prompt(unit, variants):
    variants_text = '\n\n'.join(f'[{name}]\n{data["companion"]}' for name, data in variants.items())
    return f'''Create one evidence-preserving, extreme-readability reader companion from the eligible candidate companions below. Do not average their prose. Use the strongest function from each: direct evidence labels, plain-language explanations, controlled-language action steps where present, and a layered reading path. Do not invent facts outside the source metadata and excerpt. Do not rewrite or replace the original.

Your companion must use three labeled layers: **Scan** (one-minute model), **Use** (a reading route with a concrete task), and **Verify** (limits, historical context, and source link). It must define needed terms, name the high-friction feature, include a next reading step, include the canonical source URL, and state: “This guide does not replace the original text.” Use 550–750 words.

SOURCE METADATA
Title: {unit['title']}
Author: {unit['author']}
Canonical URL: {unit['url']}
Family: {unit['family']}
Friction mechanism: {unit['friction_type']}
Preservation boundary: {unit['adaptation_limit']}
Source excerpt: {unit['excerpt']}

ELIGIBLE COMPANIONS
{variants_text}

Return JSON only.'''


def one(task):
    unit, variants = task
    client = OpenAI()
    last = None
    for attempt in range(4):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{'role': 'system', 'content': 'You produce source-bound, layered reader companions. Output valid JSON only.'},
                          {'role': 'user', 'content': make_prompt(unit, variants)}],
                response_format=SCHEMA, max_completion_tokens=1400)
            value = json.loads(response.choices[0].message.content)
            return {'gutenberg_id': unit['gutenberg_id'], 'variant': 'amalgamated', 'model': MODEL, **value}
        except Exception as exc:
            last = str(exc); time.sleep(2 ** attempt)
    return {'gutenberg_id': unit['gutenberg_id'], 'variant': 'amalgamated', 'model': MODEL, 'error': last}


def main():
    units = {unit['gutenberg_id']: unit for unit in json.loads(UNITS.read_text(encoding='utf-8'))['units']}
    initial = [json.loads(line) for line in INITIAL.read_text(encoding='utf-8').splitlines() if line.strip()]
    grouped = {}
    for row in initial:
        grouped.setdefault(row['gutenberg_id'], {})[row['variant']] = row
    existing = {}
    if OUT.exists():
        for line in OUT.read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if 'error' not in row:
                existing[row['gutenberg_id']] = row
    tasks = [(unit, grouped[gid]) for gid, unit in units.items() if gid not in existing]
    print(json.dumps({'model': MODEL, 'cached': len(existing), 'to_generate': len(tasks)}))
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        new_rows = list(pool.map(one, tasks))
    rows = list(existing.values()) + new_rows
    rows.sort(key=lambda row: int(row['gutenberg_id']))
    OUT.write_text('\n'.join(json.dumps(row, ensure_ascii=False) for row in rows) + '\n', encoding='utf-8')
    print(json.dumps({'stored': len(rows), 'failures': sum('error' in row for row in rows)}, indent=2))


if __name__ == '__main__':
    main()
