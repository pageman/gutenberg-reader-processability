#!/usr/bin/env python3
"""Resolve three source-text gaps using the documented Gutenberg rsync mirror."""
import csv
import html
import json
import re
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
ORIGINAL = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_corpus/gutenberg_100_candidates.csv')
CORPUS = ROOT / 'experiment_corpus.csv'
TEXT_DIR = ROOT / 'source_texts'
LOG_PATH = ROOT / 'retrieval_log.json'
MANIFEST = ROOT / 'source_gap_resolution.json'
REMOTE = 'rsync.ibiblio.org::gutenberg-epub'

REPLACEMENT = {
    'old_id': '37157',
    'new_id': '39713',
    'title': 'The Foundations of Science: Science and Hypothesis, The Value of Science, Science and Method',
    'author': 'Henri Poincaré',
    'url': 'https://www.gutenberg.org/ebooks/39713',
    'friction_type': 'cross-disciplinary scientific philosophy',
    'rationale': 'The collected work moves among mathematics, probability, physics, method, and scientific explanation, requiring readers to track shifts between technical and philosophical claims.',
    'adaptation_limit': 'A guide must preserve Poincaré’s distinction between scientific convention, mathematical argument, and philosophical interpretation.',
    'replacement_note': 'Replaced Gutenberg #37157 because its documented rsync generated directory contains only metadata and no text or EPUB files.'
}


def now():
    return datetime.now(timezone.utc).isoformat()


def run_rsync(remote, target):
    result = subprocess.run(['rsync', '-a', '--partial', '--timeout=90', remote, str(target)], text=True, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1000:])


def epub_to_text(epub_path, target):
    with zipfile.ZipFile(epub_path) as archive:
        files = [name for name in archive.namelist() if name.lower().endswith(('.xhtml', '.html', '.htm')) and 'nav' not in name.lower()]
        parts = []
        for name in files:
            raw = archive.read(name).decode('utf-8', errors='ignore')
            text = re.sub(r'(?is)<(script|style).*?>.*?</\1>', ' ', raw)
            text = re.sub(r'(?s)<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', html.unescape(text)).strip()
            if len(text) > 100:
                parts.append(text)
    target.write_text('\n\n'.join(parts), encoding='utf-8')


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    with ORIGINAL.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    fields = list(rows[0].keys()) + ['experiment_replacement_note']
    for row in rows:
        row['experiment_replacement_note'] = ''
        if row['gutenberg_id'] == REPLACEMENT['old_id']:
            row.update({
                'title': REPLACEMENT['title'], 'author': REPLACEMENT['author'], 'gutenberg_id': REPLACEMENT['new_id'],
                'url': REPLACEMENT['url'], 'friction_type': REPLACEMENT['friction_type'],
                'rationale': REPLACEMENT['rationale'], 'adaptation_limit': REPLACEMENT['adaptation_limit'],
                'experiment_replacement_note': REPLACEMENT['replacement_note']
            })
    with CORPUS.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)

    converted = []
    for ebook_id in ('1150', '5001'):
        epub = ROOT / f'pg{ebook_id}.epub'
        if not epub.exists():
            run_rsync(f'{REMOTE}/{ebook_id}/pg{ebook_id}.epub', epub)
        text_target = TEXT_DIR / f'pg{ebook_id}.txt'
        epub_to_text(epub, text_target)
        converted.append({'id': ebook_id, 'method': 'EPUB-to-text extraction from documented rsync generated mirror', 'bytes': text_target.stat().st_size})

    text_target = TEXT_DIR / 'pg39713.txt'
    if not text_target.exists():
        run_rsync(f'{REMOTE}/39713/pg39713.txt', text_target)
    replacement_record = {'id': '39713', 'method': 'direct text retrieval from documented rsync generated mirror', 'bytes': text_target.stat().st_size}

    log = json.loads(LOG_PATH.read_text(encoding='utf-8'))
    record_map = {record['gutenberg_id']: record for record in log['records'] if record['gutenberg_id'] not in {'1150', '5001', '37157'}}
    for item in converted:
        record_map[item['id']] = {'gutenberg_id': item['id'], 'status': 'retrieved_from_epub', 'bytes': item['bytes'], 'checked_at': now()}
    record_map['39713'] = {'gutenberg_id': '39713', 'status': 'retrieved', 'bytes': replacement_record['bytes'], 'checked_at': now()}
    log['records'] = [record_map[k] for k in sorted(record_map, key=lambda value: int(value))]
    log['summary'] = {'total': 100, 'available_local': 100, 'failed': 0, 'completed_at': now(), 'source_gap_resolution': 'Two EPUB fallbacks; one documented substitute for metadata-only Gutenberg #37157.'}
    LOG_PATH.write_text(json.dumps(log, indent=2), encoding='utf-8')

    MANIFEST.write_text(json.dumps({
        'created_at': now(),
        'epub_fallbacks': converted,
        'replacement': REPLACEMENT,
        'replacement_retrieval': replacement_record,
        'note': 'The experiment has 100 locally available source texts. Its study corpus differs from the original candidate corpus at one explicitly documented replacement only.'
    }, indent=2), encoding='utf-8')
    print(json.dumps({'source_texts_available': len(list(TEXT_DIR.glob('pg*.txt'))), 'replacement': REPLACEMENT['new_id']}, indent=2))


if __name__ == '__main__':
    main()
