#!/usr/bin/env python3
"""Build a distinct 100-work Gutenberg readability-candidate corpus."""
import csv
import json
from pathlib import Path

INPUT = Path('/home/ubuntu/collect_gutenberg_high_friction_works.json')
OUT_DIR = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_corpus')

REPLACEMENTS = [
    {
        'family': 'Drama, poetry, satire, and archaic verse',
        'title': 'The Iliad',
        'author': 'Homer, translated by Alexander Pope',
        'gutenberg_id': '6130',
        'url': 'https://www.gutenberg.org/ebooks/6130',
        'friction_type': 'elevated translation and epic allusion',
        'rationale': 'Pope’s heroic couplets, formal invocations, catalogues, divine interventions, and Homeric social world require readers to separate plot from layered epic convention.',
        'adaptation_limit': 'A guide can add episode maps and glosses, but must preserve the translation’s stylistic identity and the poem’s ethical ambiguity.',
        'replacement_note': 'Replaces a duplicate record from another family; Gutenberg record directly verified.'
    },
    {
        'family': 'Drama, poetry, satire, and archaic verse',
        'title': 'Plays of Sophocles: Oedipus the King; Oedipus at Colonus; Antigone',
        'author': 'Sophocles, translated by Francis Storr',
        'gutenberg_id': '31',
        'url': 'https://www.gutenberg.org/ebooks/31',
        'friction_type': 'choral convention and tragic inference',
        'rationale': 'Choral odes, offstage action, mythic backstory, dramatic irony, and translated tragic conventions require contextual inference beyond surface sentence simplicity.',
        'adaptation_limit': 'Keep choral structure, uncertainty, and performance cues; a prose-only retelling loses the plays’ dramatic reasoning.',
        'replacement_note': 'Replaces a duplicate record from another family; Gutenberg record directly verified.'
    },
    {
        'family': 'Drama, poetry, satire, and archaic verse',
        'title': 'The Song of Roland',
        'author': 'Anonymous, translated by C. K. Scott-Moncrieff',
        'gutenberg_id': '391',
        'url': 'https://www.gutenberg.org/ebooks/391',
        'friction_type': 'medieval epic convention and historical distance',
        'rationale': 'Laisses, formulaic repetition, feudal loyalty, religious conflict, and legendary history demand a cultural map that modern readers rarely possess.',
        'adaptation_limit': 'Provide cultural and historical context without converting the poem’s medieval ideology into modern endorsement or omission.',
        'replacement_note': 'Replaces a duplicate record from another family; Gutenberg record directly verified.'
    },
]

data = json.loads(INPUT.read_text(encoding='utf-8'))
corpus = []
seen_ids = set()
family_count = {}

for result in data['results']:
    family = result['output']['family']
    family_count.setdefault(family, 0)
    for line in result['output']['records'].splitlines():
        parts = [part.strip() for part in line.split('|', 6)]
        if len(parts) != 7:
            raise ValueError(f'Unexpected record pattern: {line}')
        title, author, gid, url, friction, rationale, limit = parts
        if gid in seen_ids:
            continue
        seen_ids.add(gid)
        family_count[family] += 1
        corpus.append({
            'family': family,
            'title': title,
            'author': author,
            'gutenberg_id': gid,
            'url': url,
            'friction_type': friction,
            'rationale': rationale,
            'adaptation_limit': limit,
            'replacement_note': ''
        })

for replacement in REPLACEMENTS:
    if replacement['gutenberg_id'] in seen_ids:
        raise ValueError(f'Duplicate replacement ID: {replacement["gutenberg_id"]}')
    seen_ids.add(replacement['gutenberg_id'])
    family_count[replacement['family']] += 1
    corpus.append(replacement)

if len(corpus) != 100 or len(seen_ids) != 100:
    raise ValueError(f'Expected 100 unique records, found {len(corpus)} records and {len(seen_ids)} IDs')

if any(count != 10 for count in family_count.values()):
    raise ValueError(f'Each family must contain 10 records: {family_count}')

OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / 'gutenberg_100_candidates.json').write_text(json.dumps({'records': corpus, 'family_count': family_count}, indent=2), encoding='utf-8')
with (OUT_DIR / 'gutenberg_100_candidates.csv').open('w', encoding='utf-8', newline='') as output:
    writer = csv.DictWriter(output, fieldnames=list(corpus[0].keys()))
    writer.writeheader()
    writer.writerows(corpus)
print(json.dumps({'record_count': len(corpus), 'unique_ids': len(seen_ids), 'family_count': family_count}, indent=2))
