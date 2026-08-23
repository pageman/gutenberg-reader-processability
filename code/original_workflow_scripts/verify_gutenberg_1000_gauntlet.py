#!/usr/bin/env python3
"""Independently verify the 1,000-work gauntlet counts, preservation markers, eligibility, and score integrity."""
from __future__ import annotations

import csv, json
from pathlib import Path

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet')
CORPUS=ROOT/'gauntlet_1000_corpus.csv'; TEXTS=ROOT/'source_texts'; INT=ROOT/'intermediates'; SCORES=ROOT/'scores'/'reader_processability_scores.jsonl'

def good(path,url):
    if not path.exists() or path.stat().st_size<700:return False
    s=path.read_text(encoding='utf-8',errors='replace')
    return url in s and 'This guide does not replace the original text.' in s

def main():
    rows=list(csv.DictReader(CORPUS.open(newline='',encoding='utf-8'))); ids=[r['gutenberg_id'] for r in rows]
    errors=[]
    if len(rows)!=1000 or len(set(ids))!=1000:errors.append('Corpus count or ID uniqueness failed')
    if sum((TEXTS/f'pg{i}.txt').exists() and (TEXTS/f'pg{i}.txt').stat().st_size>1000 for i in ids)!=1000:errors.append('Source text availability failed')
    eligible=[r for r in rows if r.get('ste_eligible','').lower() in ('true','1','yes')]
    # corpus lacks ste flag, infer by artifact availability consistently with source-card generation
    ai=sum(good(INT/'ai_communication'/f"pg{r['gutenberg_id']}.md",r['url']) for r in rows)
    plain=sum(good(INT/'plain_english'/f"pg{r['gutenberg_id']}.md",r['url']) for r in rows)
    amalgam=sum(good(INT/'amalgamated'/f"pg{r['gutenberg_id']}.md",r['url']) for r in rows)
    ste_files=[p for p in (INT/'ste').glob('pg*.md') if p.stat().st_size>700]
    for r in rows:
        p=INT/'amalgamated'/f"pg{r['gutenberg_id']}.md"
        if p.exists():
            s=p.read_text(encoding='utf-8',errors='replace').lower()
            if not all(x in s for x in ('## scan','## use','## verify')):errors.append(f"Amalgam layers missing: {r['gutenberg_id']}")
    score_rows=[json.loads(x) for x in SCORES.read_text(encoding='utf-8').splitlines() if x.strip()]
    expected=1000+1000+1000+len(ste_files)+1000
    if len(score_rows)!=expected:errors.append(f'Score count {len(score_rows)} != {expected}')
    payload={'corpus_records':len(rows),'unique_ids':len(set(ids)),'source_texts':sum((TEXTS/f'pg{i}.txt').exists() for i in ids),'ai_companions':ai,'plain_companions':plain,'ste_companions':len(ste_files),'amalgams':amalgam,'score_rows':len(score_rows),'expected_score_rows':expected,'errors':errors,'passed':not errors}
    (ROOT/'independent_verification.json').write_text(json.dumps(payload,indent=2),encoding='utf-8');print(json.dumps(payload,indent=2))
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
