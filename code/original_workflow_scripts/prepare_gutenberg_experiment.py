#!/usr/bin/env python3
"""Prepare fixed, source-linked reader-companion units from 100 Gutenberg texts."""
import csv
import json
import math
import re
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
CORPUS = ROOT / 'experiment_corpus.csv'
TEXT_DIR = ROOT / 'source_texts'
OUT = ROOT / 'prepared_units.json'
FEATURES = ROOT / 'baseline_text_features.csv'

STE_FAMILIES = {
    'Science, mathematics, astronomy, physics, chemistry, and engineering',
    'Medicine, health, anatomy, natural history, and agricultural science',
    'Reference works, etiquette, domestic manuals, rhetoric, and self-improvement',
}


def strip_boilerplate(text):
    start = re.search(r'\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*', text, re.I | re.S)
    if start:
        text = text[start.end():]
    end = re.search(r'\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*', text, re.I | re.S)
    if end:
        text = text[:end.start()]
    return text.strip()


def paragraphs(text):
    values = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n+', text)]
    return [p for p in values if len(p.split()) >= 35 and not re.fullmatch(r'[A-Z0-9 .,:;\-—]+', p)]


def syllables(word):
    word = re.sub('[^a-z]', '', word.lower())
    if not word:
        return 0
    groups = re.findall(r'[aeiouy]+', word)
    count = len(groups)
    if word.endswith('e') and count > 1:
        count -= 1
    return max(1, count)


def text_features(text):
    words = re.findall(r"[A-Za-z][A-Za-z'’-]*", text)
    sentences = [x for x in re.split(r'(?<=[.!?])\s+', text) if len(x.split()) >= 3]
    word_count = len(words)
    sentence_count = max(1, len(sentences))
    avg_sentence = word_count / sentence_count
    avg_word = sum(len(w) for w in words) / max(1, word_count)
    syllable_total = sum(syllables(w) for w in words)
    flesch = 206.835 - 1.015 * avg_sentence - 84.6 * (syllable_total / max(1, word_count))
    long_word_ratio = sum(len(w) >= 9 for w in words) / max(1, word_count)
    long_sentence_ratio = sum(len(re.findall(r"[A-Za-z][A-Za-z'’-]*", s)) >= 30 for s in sentences) / sentence_count
    return {
        'word_count': word_count, 'sentence_count': sentence_count,
        'avg_sentence_words': round(avg_sentence, 2), 'avg_word_chars': round(avg_word, 2),
        'flesch_estimate': round(flesch, 2), 'long_word_ratio': round(long_word_ratio, 3),
        'long_sentence_ratio': round(long_sentence_ratio, 3)
    }


def select_excerpt(text):
    ps = paragraphs(text)
    if not ps:
        return re.sub(r'\s+', ' ', text)[:3000]
    lower = max(0, int(len(ps) * 0.10))
    upper = max(lower + 1, int(len(ps) * 0.90))
    candidates = ps[lower:upper]
    def burden(p):
        feature = text_features(p)
        return feature['avg_sentence_words'] + feature['avg_word_chars'] * 2 + feature['long_word_ratio'] * 35
    chosen = max(candidates, key=burden)
    words = chosen.split()
    if len(words) < 180:
        idx = ps.index(chosen)
        extra = ps[idx + 1] if idx + 1 < len(ps) else ''
        chosen = (chosen + ' ' + extra).strip()
    return ' '.join(chosen.split()[:500])


def main():
    with CORPUS.open(encoding='utf-8', newline='') as f:
        records = list(csv.DictReader(f))
    units = []
    feature_rows = []
    for record in records:
        gid = record['gutenberg_id']
        path = TEXT_DIR / f'pg{gid}.txt'
        raw = path.read_text(encoding='utf-8', errors='ignore')
        clean = strip_boilerplate(raw)
        excerpt = select_excerpt(clean)
        full_features = text_features(clean)
        excerpt_features = text_features(excerpt)
        eligible = record['family'] in STE_FAMILIES
        unit = {
            'gutenberg_id': gid, 'title': record['title'], 'author': record['author'], 'url': record['url'],
            'family': record['family'], 'friction_type': record['friction_type'],
            'source_rationale': record['rationale'], 'adaptation_limit': record['adaptation_limit'],
            'ste_eligible': eligible, 'excerpt': excerpt, 'excerpt_features': excerpt_features,
            'full_features': full_features, 'experiment_replacement_note': record.get('experiment_replacement_note', '')
        }
        units.append(unit)
        feature_rows.append({
            'gutenberg_id': gid, 'title': record['title'], 'family': record['family'], 'ste_eligible': eligible,
            **full_features, **{f'excerpt_{k}': v for k, v in excerpt_features.items()}
        })
    OUT.write_text(json.dumps({'units': units, 'method': 'The same deterministic representative excerpt was used for all companion variants per work.'}, indent=2), encoding='utf-8')
    with FEATURES.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(feature_rows[0].keys()))
        writer.writeheader(); writer.writerows(feature_rows)
    print(json.dumps({'units': len(units), 'ste_eligible': sum(u['ste_eligible'] for u in units)}, indent=2))


if __name__ == '__main__':
    main()
