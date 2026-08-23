#!/usr/bin/env python3
"""Generate remaining companion variants with a robust delimiter protocol."""
from __future__ import annotations

import concurrent.futures as futures
import json
import os
import re
import time
from pathlib import Path
from openai import OpenAI

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet')
CARDS = ROOT / 'baseline' / 'source_cards.json'
OUT = ROOT / 'intermediates'
MODEL = 'gpt-5-mini'
MAX_WORKERS = 10


def path(card, variant): return OUT / variant / f"pg{card['gutenberg_id']}.md"

def usable(p, url):
    if not p.exists() or p.stat().st_size < 700: return False
    s = p.read_text(encoding='utf-8', errors='replace')
    return url in s and 'This guide does not replace the original text.' in s and len(s.split()) >= 170

def prompt(card, missing):
    segments = []
    if 'ai_communication' in missing:
        segments.append('<<AI_COMMUNICATION>>\nWrite 230–300 words. Use headings: Purpose; What to Notice; Reading Route; Evidence and Limits; Essential Terms; Next Step. Use direct actor–claim language.')
    if 'plain_english' in missing:
        segments.append('<<PLAIN_ENGLISH>>\nWrite 230–300 words. Use headings: Start Here; What the Work Is Doing; A Simple Map; Hard Parts; Essential Terms; Next Step. Use plain adult English, explicit transitions, and no patronizing tone.')
    if 'ste' in missing:
        segments.append('<<STE>>\nWrite 200–260 words. Use headings: Scope; Before You Read; Read in This Order; Terms to Check; Source Limits; Next Step. Use short active sentences. Do not use: shall, utilize, ensure, verify, confirm, implement, facilitate, leverage, approximately, adequate, sufficient, obtain, procure, assist, identify, locate, inspect, require, perform, initiate, commence, terminate, proceed, maintain, retain, modify, calibrate, monitor, provide, notify, transport, optimize, maximize, minimize. Do not start a sentence with It is or There are.')
    return f"""Create only the requested non-destructive reader companion sections below. Do not rewrite the original, invent events or claims, assert current truth for historical claims, or judge literary value. Do not quote, copy, or closely paraphrase more than 12 consecutive words from the source excerpt. Every section must include the exact URL {card['url']} and the exact sentence: This guide does not replace the original text.

WORK: {card['title']} — {card['author']}
FAMILY: {card['family']}
KNOWN FRICTION: {card['friction_type']}
PRESERVATION LIMIT: {card['adaptation_limit']}
OPENING EXCERPT:\n{card['source_excerpt'][:5000]}\n\nHIGH-FRICTION POINTER:\n{card['high_friction_excerpt'][:2500]}\n
Return sections using exactly these delimiters, with no prose before the first delimiter:\n""" + '\n'.join(segments)

def split_sections(text):
    matches = list(re.finditer(r'^<<(AI_COMMUNICATION|PLAIN_ENGLISH|STE)>>\s*$', text, flags=re.M))
    out = {}
    for i, m in enumerate(matches):
        end = matches[i+1].start() if i+1 < len(matches) else len(text)
        key = {'AI_COMMUNICATION':'ai_communication','PLAIN_ENGLISH':'plain_english','STE':'ste'}[m.group(1)]
        out[key] = text[m.end():end].strip()
    return out

def one(card):
    allowed = ['ai_communication','plain_english'] + (['ste'] if card['ste_eligible'] else [])
    missing = [v for v in allowed if not usable(path(card,v), card['url'])]
    if not missing: return {'gutenberg_id':card['gutenberg_id'],'status':'cached','written':[]}
    client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'), base_url=os.environ.get('OPENAI_API_BASE'))
    for attempt in range(3):
        try:
            r = client.chat.completions.create(model=MODEL, messages=[{'role':'system','content':'You create accurate source-bound reading aids. Follow delimiter format exactly.'},{'role':'user','content':prompt(card,missing)}], max_completion_tokens=2400)
            content = r.choices[0].message.content
            if not content: raise ValueError('empty model content')
            sections = split_sections(content)
            written=[]
            for v in missing:
                t = sections.get(v,'')
                if len(t.split()) < 170 or card['url'] not in t or 'This guide does not replace the original text.' not in t:
                    raise ValueError(f'invalid {v}')
                p=path(card,v); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(t+'\n',encoding='utf-8'); written.append(v)
            return {'gutenberg_id':card['gutenberg_id'],'status':'generated','written':written}
        except Exception as e:
            if attempt==2: return {'gutenberg_id':card['gutenberg_id'],'status':f'failed:{str(e)[:150]}','written':[]}
            time.sleep(2**attempt)

def main():
    cards=json.loads(CARDS.read_text(encoding='utf-8')); results=[]
    with futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        for r in ex.map(one,cards):
            results.append(r)
            if len(results)%25==0:
                (ROOT/'bundled_v2_progress.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
                print(json.dumps({'completed':len(results),'total':len(cards)},indent=2),flush=True)
    summary={'model':MODEL,'workers':MAX_WORKERS,'works':len(cards),'generated':sum(x['status']=='generated' for x in results),'cached':sum(x['status']=='cached' for x in results),'failed':[x for x in results if x['status'].startswith('failed')]}
    (ROOT/'bundled_v2_progress.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    (ROOT/'bundled_v2_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
