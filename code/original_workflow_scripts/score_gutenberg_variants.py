#!/usr/bin/env python3
"""Score original excerpts and reader companions on all 100 reader-processability dimensions."""
import concurrent.futures as cf
import json
import re
import time
from pathlib import Path

from openai import OpenAI

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
UNITS_PATH = ROOT / 'prepared_units.json'
INITIAL = ROOT / 'variants_initial.jsonl'
AMALGAM = ROOT / 'variants_amalgamated.jsonl'
RUBRIC = Path('/home/ubuntu/skills/reader-processability-measurement/references/reader_processability_rubric.md')
OUT = ROOT / 'reader_processability_scores.jsonl'
MODEL = 'gpt-5-mini'


def load_rubric():
    rows = []
    for line in RUBRIC.read_text(encoding='utf-8').splitlines():
        match = re.match(r'\| (R\d+) \| ([^|]+) \| ([^|]+) \|', line)
        if match:
            rows.append({'id': match.group(1), 'family': match.group(2).strip(), 'dimension': match.group(3).strip()})
    if len(rows) != 100:
        raise RuntimeError(f'Expected 100 rubric rows, found {len(rows)}')
    return rows


RUBRIC_ROWS = load_rubric()
RUBRIC_TEXT = '\n'.join(f"{r['id']} ({r['family']}): {r['dimension']}" for r in RUBRIC_ROWS)
SCORE_PROPERTIES = {row['id']: {'type': 'integer', 'minimum': 0, 'maximum': 4} for row in RUBRIC_ROWS}
SCHEMA = {
    'type': 'json_schema', 'json_schema': {'name': 'reader_processability_score', 'strict': True,
      'schema': {'type': 'object', 'properties': {
          'scores': {'type': 'object', 'properties': SCORE_PROPERTIES, 'required': [r['id'] for r in RUBRIC_ROWS], 'additionalProperties': False},
          'family_notes': {'type': 'object', 'properties': {
              'lexical': {'type': 'string'}, 'sentence': {'type': 'string'}, 'structure': {'type': 'string'},
              'concept_evidence': {'type': 'string'}, 'task': {'type': 'string'}, 'inclusion': {'type': 'string'}},
              'required': ['lexical', 'sentence', 'structure', 'concept_evidence', 'task', 'inclusion'], 'additionalProperties': False},
          'overall_note': {'type': 'string'}},
      'required': ['scores', 'family_notes', 'overall_note'], 'additionalProperties': False}}
}


def artifact_prompt(unit, artifact):
    return f'''You are a careful document analyst. Score one artifact with the 100-dimension Reader-Processability Rubric. This is a structured analyst judgment, not reader-study evidence. Score only for this declared reader and task: an adult general reader with strong basic literacy but no specialist training in the work’s original domain, time period, language conventions, or cultural setting. The reader wants to understand the work’s purpose or story architecture, locate a high-friction passage or concept, distinguish original text from editorial support, and take a productive next reading step.

Use 0 for absent or harmful; 1 for weak or repair-heavy; 2 for usable with substantial friction; 3 for reliable for this reader/task; and 4 for strong and independently usable. Do not reward a companion for inventing sources or oversimplifying historical, literary, scientific, or philosophical complexity. Score visual dimensions based only on usable text structure, labels, and scan devices present in the artifact, not imaginary formatting. An unaltered original excerpt should score low on navigation, task support, and stated reader scope when those supports are absent.

WORK METADATA
Title: {unit['title']}
Author: {unit['author']}
Family: {unit['family']}
Friction mechanism: {unit['friction_type']}
Source-preservation boundary: {unit['adaptation_limit']}

ARTIFACT STATE: {artifact['variant']}
ARTIFACT CONTENT
{artifact['content']}

RUBRIC
{RUBRIC_TEXT}

Return only the requested JSON.'''


def score(task):
    unit, artifact = task
    client = OpenAI()
    last = None
    for attempt in range(4):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{'role': 'system', 'content': 'You output rigorous structured rubric scores with no invented evidence.'},
                          {'role': 'user', 'content': artifact_prompt(unit, artifact)}],
                response_format=SCHEMA, max_completion_tokens=1800)
            value = json.loads(response.choices[0].message.content)
            return {'gutenberg_id': unit['gutenberg_id'], 'variant': artifact['variant'], 'model': MODEL, **value}
        except Exception as exc:
            last = str(exc); time.sleep(2 ** attempt)
    return {'gutenberg_id': unit['gutenberg_id'], 'variant': artifact['variant'], 'model': MODEL, 'error': last}


def main():
    units = {u['gutenberg_id']: u for u in json.loads(UNITS_PATH.read_text(encoding='utf-8'))['units']}
    initial_rows = [json.loads(line) for line in INITIAL.read_text(encoding='utf-8').splitlines() if line.strip()]
    amalgam_rows = [json.loads(line) for line in AMALGAM.read_text(encoding='utf-8').splitlines() if line.strip()]
    artifacts = []
    for unit in units.values():
        artifacts.append((unit, {'variant': 'original_excerpt', 'content': unit['excerpt']}))
    for row in initial_rows + amalgam_rows:
        artifacts.append((units[row['gutenberg_id']], {'variant': row['variant'], 'content': row['companion']}))
    existing = {}
    if OUT.exists():
        for line in OUT.read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if 'error' not in row:
                existing[(row['gutenberg_id'], row['variant'])] = row
    tasks = [pair for pair in artifacts if (pair[0]['gutenberg_id'], pair[1]['variant']) not in existing]
    print(json.dumps({'model': MODEL, 'cached': len(existing), 'to_score': len(tasks), 'total_expected': len(artifacts)}))
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        new_rows = list(pool.map(score, tasks))
    rows = list(existing.values()) + new_rows
    rows.sort(key=lambda r: (int(r['gutenberg_id']), r['variant']))
    OUT.write_text('\n'.join(json.dumps(row, ensure_ascii=False) for row in rows) + '\n', encoding='utf-8')
    print(json.dumps({'stored': len(rows), 'failures': sum('error' in r for r in rows)}, indent=2))


if __name__ == '__main__':
    main()
