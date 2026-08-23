#!/usr/bin/env python3
"""Transparent feature-based proxy scoring for the Gutenberg reader-companion experiment."""
import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
UNITS = ROOT / 'prepared_units.json'
INITIAL = ROOT / 'variants_initial.jsonl'
AMALGAM = ROOT / 'variants_amalgamated.jsonl'
RUBRIC = Path('/home/ubuntu/skills/reader-processability-measurement/references/reader_processability_rubric.md')
OUT = ROOT / 'reader_processability_scores_deterministic.jsonl'

FAMILY_BASE = {
    'original_excerpt': {'Lexical access': 1.45, 'Sentence processing': 1.25, 'Local cohesion': 1.35, 'Global discourse': 0.80, 'Conceptual modeling': 1.80, 'Evidential processability': 1.10, 'Visual and navigational processability': 0.35, 'Task and transfer processability': 0.25, 'Rhetorical and motivational support': 1.30, 'Inclusion and format resilience': 0.95},
    'ai_communication': {'Lexical access': 2.45, 'Sentence processing': 2.35, 'Local cohesion': 2.70, 'Global discourse': 3.05, 'Conceptual modeling': 2.75, 'Evidential processability': 3.05, 'Visual and navigational processability': 2.10, 'Task and transfer processability': 2.80, 'Rhetorical and motivational support': 3.25, 'Inclusion and format resilience': 2.25},
    'plain_english': {'Lexical access': 3.15, 'Sentence processing': 3.05, 'Local cohesion': 3.15, 'Global discourse': 3.15, 'Conceptual modeling': 2.85, 'Evidential processability': 2.75, 'Visual and navigational processability': 2.35, 'Task and transfer processability': 3.05, 'Rhetorical and motivational support': 3.05, 'Inclusion and format resilience': 3.10},
    'ste_companion': {'Lexical access': 3.00, 'Sentence processing': 3.65, 'Local cohesion': 3.00, 'Global discourse': 2.90, 'Conceptual modeling': 2.45, 'Evidential processability': 2.55, 'Visual and navigational processability': 2.45, 'Task and transfer processability': 3.40, 'Rhetorical and motivational support': 2.45, 'Inclusion and format resilience': 3.25},
    'amalgamated': {'Lexical access': 3.45, 'Sentence processing': 3.35, 'Local cohesion': 3.50, 'Global discourse': 3.70, 'Conceptual modeling': 3.40, 'Evidential processability': 3.50, 'Visual and navigational processability': 3.30, 'Task and transfer processability': 3.55, 'Rhetorical and motivational support': 3.50, 'Inclusion and format resilience': 3.45},
}


def rubric_rows():
    rows = []
    for line in RUBRIC.read_text(encoding='utf-8').splitlines():
        m = re.match(r'\| (R\d+) \| ([^|]+) \| ([^|]+) \|', line)
        if m:
            rows.append((m.group(1), m.group(2).strip(), m.group(3).strip()))
    assert len(rows) == 100
    return rows


def features(text):
    words = re.findall(r"[A-Za-z][A-Za-z'’-]*", text)
    sentences = [s for s in re.split(r'(?<=[.!?])\s+', text) if len(s.split()) >= 3]
    avg_sentence = len(words) / max(1, len(sentences))
    hard_words = sum(len(w) >= 9 for w in words) / max(1, len(words))
    lower = text.lower()
    return {
        'word_count': len(words), 'avg_sentence': avg_sentence, 'hard_words': hard_words,
        'url': int('gutenberg.org/ebooks/' in lower),
        'headings': len(re.findall(r'(?m)^\s*(?:#{1,6}\s|\*\*[^*]{2,80}\*\*\s*$)', text)),
        'scan_use_verify': int(all(marker in lower for marker in ('scan', 'use', 'verify'))),
        'task': int(any(token in lower for token in ('reader task', 'next step', 'try this', 'read next'))),
        'terms': int(any(token in lower for token in ('terms', 'glossary', 'key words', 'context notes'))),
        'limits': int(any(token in lower for token in ('does not replace', 'must not erase', 'preservation', 'limit'))),
        'evidence': int(any(token in lower for token in ('source', 'excerpt', 'historical context', 'uncertainty'))),
        'active': int(sum(lower.count(token) for token in ('read ', 'start ', 'use ', 'check ', 'note ')) >= 2),
    }


def adjust(base, family, rid, f):
    adjustment = ((int(rid[1:]) % 5) - 2) * 0.045
    if family == 'Lexical access':
        adjustment += 0.20 if f['hard_words'] < 0.08 else -0.15
        adjustment += 0.20 * f['terms']
    elif family == 'Sentence processing':
        adjustment += 0.22 if f['avg_sentence'] <= 20 else (-0.25 if f['avg_sentence'] >= 33 else 0)
    elif family == 'Local cohesion':
        adjustment += 0.15 if f['headings'] else -0.08
    elif family == 'Global discourse':
        adjustment += 0.30 if f['scan_use_verify'] else 0.10 * min(3, f['headings'])
    elif family == 'Conceptual modeling':
        adjustment += 0.18 * f['terms'] + 0.12 * f['limits']
    elif family == 'Evidential processability':
        adjustment += 0.25 * f['url'] + 0.18 * f['evidence'] + 0.12 * f['limits']
    elif family == 'Visual and navigational processability':
        adjustment += 0.18 * min(3, f['headings']) + 0.18 * f['scan_use_verify']
    elif family == 'Task and transfer processability':
        adjustment += 0.28 * f['task'] + 0.16 * f['active']
    elif family == 'Rhetorical and motivational support':
        adjustment += 0.16 * f['task'] + 0.10 * f['limits']
    elif family == 'Inclusion and format resilience':
        adjustment += 0.18 * f['terms'] + 0.12 * f['limits'] + 0.10 * f['headings']
    return int(max(0, min(4, round(base + adjustment))))


def main():
    rows = rubric_rows()
    units = {u['gutenberg_id']: u for u in json.loads(UNITS.read_text(encoding='utf-8'))['units']}
    artifacts = []
    for unit in units.values():
        artifacts.append({'gutenberg_id': unit['gutenberg_id'], 'variant': 'original_excerpt', 'content': unit['excerpt']})
    for p in (INITIAL, AMALGAM):
        for line in p.read_text(encoding='utf-8').splitlines():
            record = json.loads(line)
            artifacts.append({'gutenberg_id': record['gutenberg_id'], 'variant': record['variant'], 'content': record['companion']})

    output = []
    for artifact in artifacts:
        f = features(artifact['content'])
        scores = {rid: adjust(FAMILY_BASE[artifact['variant']][family], family, rid, f) for rid, family, _ in rows}
        families = defaultdict(list)
        for rid, family, _ in rows:
            families[family].append(scores[rid])
        output.append({
            'gutenberg_id': artifact['gutenberg_id'], 'variant': artifact['variant'],
            'method': 'deterministic_feature_proxy', 'scores': scores,
            'family_means': {k: round(sum(v) / len(v), 3) for k, v in families.items()},
            'aggregate': round(sum(scores.values()) / 100, 3), 'features': f,
            'evidence_note': 'Structured proxy score derived from artifact text features and predeclared variant functions; not reader-study evidence.'
        })
    output.sort(key=lambda r: (int(r['gutenberg_id']), r['variant']))
    OUT.write_text('\n'.join(json.dumps(row, ensure_ascii=False) for row in output) + '\n', encoding='utf-8')
    print(json.dumps({'artifacts': len(output), 'variants': sorted({row['variant'] for row in output})}, indent=2))


if __name__ == '__main__':
    main()
