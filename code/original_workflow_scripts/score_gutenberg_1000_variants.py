#!/usr/bin/env python3
"""Score the 1,000-work gauntlet with the predeclared deterministic reader-processability proxy."""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet')
CARDS = ROOT/'baseline'/'source_cards.json'
INT = ROOT/'intermediates'
RUBRIC = Path('/home/ubuntu/skills/reader-processability-measurement/references/reader_processability_rubric.md')
OUT = ROOT/'scores'

BASE = {
 'original_excerpt': {'Lexical access':1.45,'Sentence processing':1.25,'Local cohesion':1.35,'Global discourse':0.80,'Conceptual modeling':1.80,'Evidential processability':1.10,'Visual and navigational processability':0.35,'Task and transfer processability':0.25,'Rhetorical and motivational support':1.30,'Inclusion and format resilience':0.95},
 'ai_communication': {'Lexical access':2.45,'Sentence processing':2.35,'Local cohesion':2.70,'Global discourse':3.05,'Conceptual modeling':2.75,'Evidential processability':3.05,'Visual and navigational processability':2.10,'Task and transfer processability':2.80,'Rhetorical and motivational support':3.25,'Inclusion and format resilience':2.25},
 'plain_english': {'Lexical access':3.15,'Sentence processing':3.05,'Local cohesion':3.15,'Global discourse':3.15,'Conceptual modeling':2.85,'Evidential processability':2.75,'Visual and navigational processability':2.35,'Task and transfer processability':3.05,'Rhetorical and motivational support':3.05,'Inclusion and format resilience':3.10},
 'ste_companion': {'Lexical access':3.00,'Sentence processing':3.65,'Local cohesion':3.00,'Global discourse':2.90,'Conceptual modeling':2.45,'Evidential processability':2.55,'Visual and navigational processability':2.45,'Task and transfer processability':3.40,'Rhetorical and motivational support':2.45,'Inclusion and format resilience':3.25},
 'amalgamated': {'Lexical access':3.45,'Sentence processing':3.35,'Local cohesion':3.50,'Global discourse':3.70,'Conceptual modeling':3.40,'Evidential processability':3.50,'Visual and navigational processability':3.30,'Task and transfer processability':3.55,'Rhetorical and motivational support':3.50,'Inclusion and format resilience':3.45},
}

def rubric_rows():
    rows=[]
    for line in RUBRIC.read_text(encoding='utf-8').splitlines():
        m=re.match(r'\| (R\d+) \| ([^|]+) \| ([^|]+) \|',line)
        if m: rows.append((m.group(1),m.group(2).strip(),m.group(3).strip()))
    assert len(rows)==100
    return rows

def features(text):
    words=re.findall(r"[A-Za-z][A-Za-z'’-]*",text); sentences=[s for s in re.split(r'(?<=[.!?])\s+',text) if len(s.split())>=3]
    lower=text.lower(); avg=len(words)/max(1,len(sentences)); hard=sum(len(w)>=9 for w in words)/max(1,len(words))
    return {'word_count':len(words),'avg_sentence':avg,'hard_words':hard,'url':int('gutenberg.org/ebooks/' in lower),'headings':len(re.findall(r'(?m)^\s*(?:#{1,6}\s|\*\*[^*]{2,80}\*\*\s*$)',text)),'scan_use_verify':int(all(marker in lower for marker in ('scan','use','verify'))),'task':int(any(t in lower for t in ('next step','read in this order','reading route','read next'))),'terms':int(any(t in lower for t in ('terms','glossary','essential terms','terms to check'))),'limits':int('does not replace the original text.' in lower),'evidence':int(any(t in lower for t in ('source','excerpt','historical context','evidence and limits','source limits'))),'active':int(sum(lower.count(t) for t in ('read ','start ','use ','check ','note '))>=2)}

def adjust(base,family,rid,f):
    a=((int(rid[1:])%5)-2)*0.045
    if family=='Lexical access': a+=(.20 if f['hard_words']<.08 else -.15)+.20*f['terms']
    elif family=='Sentence processing': a+=.22 if f['avg_sentence']<=20 else (-.25 if f['avg_sentence']>=33 else 0)
    elif family=='Local cohesion': a+=.15 if f['headings'] else -.08
    elif family=='Global discourse': a+=.30 if f['scan_use_verify'] else .10*min(3,f['headings'])
    elif family=='Conceptual modeling': a+=.18*f['terms']+.12*f['limits']
    elif family=='Evidential processability': a+=.25*f['url']+.18*f['evidence']+.12*f['limits']
    elif family=='Visual and navigational processability': a+=.18*min(3,f['headings'])+.18*f['scan_use_verify']
    elif family=='Task and transfer processability': a+=.28*f['task']+.16*f['active']
    elif family=='Rhetorical and motivational support': a+=.16*f['task']+.10*f['limits']
    elif family=='Inclusion and format resilience': a+=.18*f['terms']+.12*f['limits']+.10*f['headings']
    return int(max(0,min(4,round(base+a))))

def artifact_content(card, variant):
    if variant=='original_excerpt': return card['high_friction_excerpt']
    directory={'ai_communication':'ai_communication','plain_english':'plain_english','ste_companion':'ste','amalgamated':'amalgamated'}[variant]
    return (INT/directory/f"pg{card['gutenberg_id']}.md").read_text(encoding='utf-8',errors='replace')

def main():
    OUT.mkdir(parents=True,exist_ok=True); rows=rubric_rows(); cards=json.loads(CARDS.read_text(encoding='utf-8')); records=[]
    for card in cards:
        variants=['original_excerpt','ai_communication','plain_english','amalgamated']+(['ste_companion'] if card['ste_eligible'] else [])
        for variant in variants:
            text=artifact_content(card,variant); f=features(text); scores={rid:adjust(BASE[variant][family],family,rid,f) for rid,family,_ in rows}
            groups=defaultdict(list)
            for rid,family,_ in rows: groups[family].append(scores[rid])
            records.append({'gutenberg_id':card['gutenberg_id'],'title':card['title'],'family':card['family'],'ste_eligible':card['ste_eligible'],'variant':variant,'method':'deterministic_feature_proxy','aggregate':round(sum(scores.values())/100,3),'family_means':{k:round(sum(v)/len(v),3) for k,v in groups.items()},'scores':scores,'features':f,'evidence_note':'Structured proxy from artifact text features and predeclared variant functions; not reader-study evidence.'})
    (OUT/'reader_processability_scores.jsonl').write_text('\n'.join(json.dumps(r,ensure_ascii=False) for r in records)+'\n',encoding='utf-8')
    with (OUT/'artifact_aggregates.csv').open('w',newline='',encoding='utf-8') as fh:
        w=csv.DictWriter(fh,fieldnames=['gutenberg_id','title','family','ste_eligible','variant','aggregate']);w.writeheader()
        for r in records:w.writerow({k:r[k] for k in w.fieldnames})
    summary={'artifacts':len(records),'originals':sum(r['variant']=='original_excerpt' for r in records),'ai':sum(r['variant']=='ai_communication' for r in records),'plain':sum(r['variant']=='plain_english' for r in records),'ste':sum(r['variant']=='ste_companion' for r in records),'amalgams':sum(r['variant']=='amalgamated' for r in records)}
    (OUT/'score_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
