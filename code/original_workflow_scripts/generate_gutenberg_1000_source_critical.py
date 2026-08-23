#!/usr/bin/env python3
"""Generate 1,000 source-bound Reader-Context and Source-Critical Companions."""
from __future__ import annotations
import concurrent.futures as futures
import json, os, re, time
from pathlib import Path
from openai import OpenAI

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet')
CARDS=ROOT/'baseline'/'source_cards.json'; OUT=ROOT/'intermediates'/'source_critical'; OUT.mkdir(parents=True,exist_ok=True)
MODEL='gpt-5-mini'; WORKERS=10

def usable(path,url):
    if not path.exists() or path.stat().st_size<850:return False
    s=path.read_text(encoding='utf-8',errors='replace')
    needed=['Source Position','Context Before Interpretation','Terms to Unpack','Interpretation Boundary','Verification Step','Next Reading Action','This guide does not replace the original text.',url]
    return all(x.lower() in s.lower() for x in needed) and 230<=len(s.split())<=380

def prompt(c):
    return f"""Write one 240–330 word Reader-Context and Source-Critical Companion for this Project Gutenberg source.

Work: {c['title']} — {c['author']}
Family: {c['family']}
Known reader friction: {c['friction_type']}
Preservation limit: {c['adaptation_limit']}
Canonical source: {c['url']}
Opening excerpt: {c['source_excerpt'][:4200]}
High-friction pointer: {c['high_friction_excerpt'][:1800]}

Use exactly these Markdown headings: Source Position; Context Before Interpretation; Terms to Unpack; Interpretation Boundary; Verification Step; Next Reading Action.
Use only facts from this source card and excerpt. Do not invent biography, publication dates, history, scholarly consensus, or current advice. Do not quote or closely copy more than 12 consecutive source words. In Verification Step, include {c['url']}. Include exactly: This guide does not replace the original text. Treat historical claims as source context, not current truth. Return only the guide."""

def one(c):
    p=OUT/f"pg{c['gutenberg_id']}.md"
    if usable(p,c['url']):return {'id':c['gutenberg_id'],'status':'cached'}
    client=OpenAI(api_key=os.environ.get('OPENAI_API_KEY'),base_url=os.environ.get('OPENAI_API_BASE'))
    for i in range(3):
        try:
            r=client.chat.completions.create(model=MODEL,messages=[{'role':'system','content':'You make precise, source-preserving reading aids.'},{'role':'user','content':prompt(c)}],max_completion_tokens=1100)
            s=r.choices[0].message.content or ''
            if not usable_text(s,c['url']):raise ValueError('schema or length gate failed')
            p.write_text(s.strip()+'\n',encoding='utf-8');return {'id':c['gutenberg_id'],'status':'generated'}
        except Exception as e:
            if i==2:return {'id':c['gutenberg_id'],'status':'failed:'+str(e)[:120]}
            time.sleep(2**i)

def usable_text(s,url):
    needed=['Source Position','Context Before Interpretation','Terms to Unpack','Interpretation Boundary','Verification Step','Next Reading Action','This guide does not replace the original text.',url]
    return all(x.lower() in s.lower() for x in needed) and 230<=len(s.split())<=380

def main():
    cards=json.loads(CARDS.read_text(encoding='utf-8')); results=[]
    with futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for r in ex.map(one,cards):
            results.append(r)
            if len(results)%25==0:(ROOT/'source_critical_progress.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print(json.dumps({'completed':len(results),'total':len(cards)},indent=2),flush=True)
    summary={'model':MODEL,'workers':WORKERS,'works':len(cards),'generated':sum(x['status']=='generated' for x in results),'cached':sum(x['status']=='cached' for x in results),'failed':[x for x in results if x['status'].startswith('failed')]}
    (ROOT/'source_critical_progress.json').write_text(json.dumps(results,indent=2),encoding='utf-8');(ROOT/'source_critical_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
