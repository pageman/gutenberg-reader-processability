#!/usr/bin/env python3
"""Append the source-critical fifth-pass scores without modifying prior gauntlet records."""
from __future__ import annotations
import json, re
from collections import defaultdict
from pathlib import Path

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet'); CARDS=ROOT/'baseline'/'source_cards.json'; PRIOR=ROOT/'scores'/'reader_processability_scores.jsonl'; OUT=ROOT/'scores'/'reader_processability_scores_5272.jsonl'; RUBRIC=Path('/home/ubuntu/skills/reader-processability-measurement/references/reader_processability_rubric.md')
BASE={'Lexical access':3.00,'Sentence processing':3.05,'Local cohesion':3.30,'Global discourse':3.30,'Conceptual modeling':3.10,'Evidential processability':3.70,'Visual and navigational processability':3.05,'Task and transfer processability':3.15,'Rhetorical and motivational support':2.85,'Inclusion and format resilience':3.15}

def rubric_rows():
 rows=[]
 for line in RUBRIC.read_text(encoding='utf-8').splitlines():
  m=re.match(r'\| (R\d+) \| ([^|]+) \| ([^|]+) \|',line)
  if m:rows.append((m.group(1),m.group(2).strip(),m.group(3).strip()))
 assert len(rows)==100;return rows
def features(text):
 w=re.findall(r"[A-Za-z][A-Za-z'’-]*",text);s=[x for x in re.split(r'(?<=[.!?])\s+',text) if len(x.split())>=3];lo=text.lower()
 return {'hard':sum(len(x)>=9 for x in w)/max(1,len(w)),'avg':len(w)/max(1,len(s)),'url':int('gutenberg.org/ebooks/' in lo),'head':len(re.findall(r'(?m)^#{1,6}\s',text)),'terms':int('terms to unpack' in lo),'boundary':int('interpretation boundary' in lo),'verify':int('verification step' in lo),'next':int('next reading action' in lo),'limit':int('this guide does not replace the original text.' in lo)}
def adjust(b,f,rid,x):
 a=((int(rid[1:])%5)-2)*.045
 if f=='Lexical access':a+=(.20 if x['hard']<.08 else -.1)+.15*x['terms']
 elif f=='Sentence processing':a+=.20 if x['avg']<=21 else (-.20 if x['avg']>=33 else 0)
 elif f=='Local cohesion':a+=.16 if x['head']>=4 else 0
 elif f=='Global discourse':a+=.15*x['head']/.0 if False else .18*(x['head']>=5)
 elif f=='Conceptual modeling':a+=.18*x['terms']+.15*x['boundary']
 elif f=='Evidential processability':a+=.26*x['url']+.22*x['verify']+.15*x['boundary']
 elif f=='Visual and navigational processability':a+=.18*min(3,x['head'])+.15*x['verify']
 elif f=='Task and transfer processability':a+=.28*x['next']+.14*x['verify']
 elif f=='Rhetorical and motivational support':a+=.12*x['next']+.10*x['boundary']
 elif f=='Inclusion and format resilience':a+=.16*x['terms']+.12*x['limit']+.10*min(3,x['head'])
 return int(max(0,min(4,round(b+a))))
def main():
 rows=rubric_rows(); prior=[json.loads(x) for x in PRIOR.read_text(encoding='utf-8').splitlines() if x.strip()];cards=json.loads(CARDS.read_text(encoding='utf-8'));added=[]
 for c in cards:
  text=(ROOT/'intermediates'/'source_critical'/f"pg{c['gutenberg_id']}.md").read_text(encoding='utf-8');x=features(text);scores={rid:adjust(BASE[fam],fam,rid,x) for rid,fam,_ in rows};group=defaultdict(list)
  for rid,fam,_ in rows:group[fam].append(scores[rid])
  added.append({'gutenberg_id':c['gutenberg_id'],'title':c['title'],'family':c['family'],'ste_eligible':c['ste_eligible'],'variant':'source_critical','method':'deterministic_feature_proxy_fifth_pass','aggregate':round(sum(scores.values())/100,3),'family_means':{k:round(sum(v)/len(v),3) for k,v in group.items()},'scores':scores,'features':x,'evidence_note':'Structured proxy from artifact text features and predeclared source-critical companion functions; not reader-study evidence.'})
 allrows=prior+added; OUT.write_text('\n'.join(json.dumps(r,ensure_ascii=False) for r in allrows)+'\n',encoding='utf-8');(ROOT/'scores'/'fifth_pass_summary.json').write_text(json.dumps({'prior_records':len(prior),'added_records':len(added),'total_records':len(allrows),'added_variant':'source_critical'},indent=2),encoding='utf-8');print(json.dumps({'prior':len(prior),'added':len(added),'total':len(allrows)},indent=2))
if __name__=='__main__':main()
