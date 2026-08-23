#!/usr/bin/env python3
"""Generate bounded reader companions with the live built-in model proxy."""
import concurrent.futures as cf
import json
import os
import time
from pathlib import Path

from openai import OpenAI

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
INPUT = ROOT / 'prepared_units.json'
OUT = ROOT / 'variants_initial.jsonl'
MODEL = 'gpt-5-mini'
MAX_WORKERS = 5

COMMON = '''You create a non-destructive reader companion for a public-domain source. Do not rewrite or replace the original. Do not invent plot, facts, citations, or current expert consensus. Treat the supplied source excerpt and metadata as the only source. State uncertainty when the excerpt cannot support a detail. The companion must include: (1) a clear orientation, (2) a reader task, (3) a map of the reading or argument path, (4) a pointer to the supplied high-friction excerpt, (5) 3–5 necessary terms or context notes, and (6) a preservation limit that says what a reader aid must not erase. Keep the title and canonical source URL visible. Use 450–650 words. The audience is an adult general reader with strong basic literacy but no specialist knowledge of the work’s original domain, period, or cultural setting.'''

STYLE = {
    'ai_communication': '''Apply the AI Communication Style: lead with the reader’s useful question, name actors and evidence status, use direct professional prose, define technical language only when needed, and preserve caveats. Do not use generic assistant filler.''',
    'plain_english': '''Apply Plain-English Expository Prose: use direct adult English, explicit transitions, short paragraphs, defined terms, and a clear explanation of cause, contrast, condition, and limit. Keep necessary complexity and historical distance visible.''',
    'ste_companion': '''Apply a limited ASD-STE100 controlled-language adaptation to this companion only. This is not certification and does not alter the source. Use short active sentences, explicit actors, no idioms, no “shall,” “utilize,” “ensure,” “verify,” “implement,” “however,” “therefore,” or “significant.” Use “must,” “should,” “can,” and “may” with their distinct meanings. Keep descriptive sentences under 25 words. This companion is allowed only because the source is technical or procedural.''',
}

SCHEMA = {
    'type': 'json_schema',
    'json_schema': {
        'name': 'reader_companion',
        'strict': True,
        'schema': {
            'type': 'object',
            'properties': {
                'companion': {'type': 'string'},
                'preservation_note': {'type': 'string'},
                'source_limits_acknowledged': {'type': 'boolean'}
            },
            'required': ['companion', 'preservation_note', 'source_limits_acknowledged'],
            'additionalProperties': False
        }
    }
}


def prompt_for(unit, variant):
    return f'''{COMMON}\n\n{STYLE[variant]}\n\nSOURCE METADATA\nTitle: {unit['title']}\nAuthor: {unit['author']}\nCanonical Gutenberg URL: {unit['url']}\nCorpus family: {unit['family']}\nObserved reader-friction mechanism: {unit['friction_type']}\nEditorial preservation boundary: {unit['adaptation_limit']}\n\nHIGH-FRICTION SOURCE EXCERPT\n{unit['excerpt']}\n\nReturn JSON only.'''


def generate(task):
    unit, variant = task
    client = OpenAI()
    messages = [
        {'role': 'system', 'content': 'You write precise, source-bound reader companions. Output strictly valid JSON.'},
        {'role': 'user', 'content': prompt_for(unit, variant)}
    ]
    last_error = None
    for attempt in range(4):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                response_format=SCHEMA,
                max_completion_tokens=1200,
            )
            value = json.loads(response.choices[0].message.content)
            return {'gutenberg_id': unit['gutenberg_id'], 'variant': variant, 'model': MODEL, **value}
        except Exception as exc:
            last_error = str(exc)
            time.sleep(2 ** attempt)
    return {'gutenberg_id': unit['gutenberg_id'], 'variant': variant, 'model': MODEL, 'error': last_error}


def main():
    units = json.loads(INPUT.read_text(encoding='utf-8'))['units']
    existing = {}
    if OUT.exists():
        for line in OUT.read_text(encoding='utf-8').splitlines():
            row = json.loads(line)
            if 'error' not in row:
                existing[(row['gutenberg_id'], row['variant'])] = row
    tasks = []
    for unit in units:
        variants = ['ai_communication', 'plain_english']
        if unit['ste_eligible']:
            variants.append('ste_companion')
        for variant in variants:
            if (unit['gutenberg_id'], variant) not in existing:
                tasks.append((unit, variant))
    print(json.dumps({'model': MODEL, 'cached': len(existing), 'to_generate': len(tasks)}))
    results = []
    with cf.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for result in executor.map(generate, tasks):
            results.append(result)
            print(f"{result['gutenberg_id']} {result['variant']} {'ERROR' if 'error' in result else 'OK'}")
    all_rows = list(existing.values()) + results
    all_rows.sort(key=lambda row: (int(row['gutenberg_id']), row['variant']))
    OUT.write_text('\n'.join(json.dumps(row, ensure_ascii=False) for row in all_rows) + '\n', encoding='utf-8')
    failures = [row for row in all_rows if 'error' in row]
    print(json.dumps({'stored': len(all_rows), 'failures': len(failures)}, indent=2))


if __name__ == '__main__':
    main()
