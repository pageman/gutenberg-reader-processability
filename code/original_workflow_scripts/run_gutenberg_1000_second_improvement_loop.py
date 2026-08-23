#!/usr/bin/env python3
"""Bounded, source-preserving improvement loop for 1,000 Gutenberg companions."""
from __future__ import annotations
import concurrent.futures as cf
import json, os, re, shutil, statistics, time
from collections import defaultdict
from pathlib import Path
from openai import OpenAI

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet')
CARDS=json.loads((ROOT/'baseline'/'source_cards.json').read_text(encoding='utf-8'))
RUBRIC=Path('/home/ubuntu/skills/reader-processability-measurement/references/reader_processability_rubric.md')
PRIOR=ROOT/'improvement_loop'
LOOP=ROOT/'second_improvement_loop'; LOOP.mkdir(exist_ok=True)
UPDATES=LOOP/'workspace_updates.md'; STATE=LOOP/'loop_state.json'; MODEL='gpt-5-mini'; MAX_ROUNDS=4; WORKERS=8
BASE={'Lexical access':3.45,'Sentence processing':3.35,'Local cohesion':3.50,'Global discourse':3.70,'Conceptual modeling':3.40,'Evidential processability':3.50,'Visual and navigational processability':3.30,'Task and transfer processability':3.55,'Rhetorical and motivational support':3.50,'Inclusion and format resilience':3.45}
REQUIRED=['## Scan','## Essential Terms','## Use','## Boundaries','## Verify','## Next Reading Step','## Source and Limit','This guide does not replace the original text.']

def rubric_rows():
    rows=[]
    for line in RUBRIC.read_text(encoding='utf-8').splitlines():
        m=re.match(r'\| (R\d+) \| ([^|]+) \| ([^|]+) \|',line)
        if m: rows.append((m.group(1),m.group(2).strip(),m.group(3).strip()))
    assert len(rows)==100
    return rows
ROWS=rubric_rows()

def features(text):
    words=re.findall(r"[A-Za-z][A-Za-z'’-]*",text); sentences=[s for s in re.split(r'(?<=[.!?])\s+',text) if len(s.split())>=3]; lower=text.lower()
    return {'hard_words':sum(len(w)>=9 for w in words)/max(1,len(words)),'avg_sentence':len(words)/max(1,len(sentences)),'url':int('gutenberg.org/ebooks/' in lower),'headings':len(re.findall(r'(?m)^\s*(?:#{1,6}\s|\*\*[^*]{2,80}\*\*\s*$)',text)),'scan_use_verify':int(all(marker in lower for marker in ('scan','use','verify'))),'task':int(any(t in lower for t in ('next reading step','next step','read in this order','reading route','read next'))),'terms':int(any(t in lower for t in ('essential terms','terms to unpack','glossary','terms to check'))),'limits':int('does not replace the original text.' in lower),'evidence':int(any(t in lower for t in ('source and limit','verification','source','historical context','evidence and limits'))),'active':int(sum(lower.count(t) for t in ('read ','start ','use ','check ','note '))>=2)}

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

def score(text):
    f=features(text); vals={rid:adjust(BASE[fam],fam,rid,f) for rid,fam,_ in ROWS}
    groups=defaultdict(list)
    for rid,fam,_ in ROWS: groups[fam].append(vals[rid])
    return round(sum(vals.values())/100,3), {k:round(sum(v)/len(v),3) for k,v in groups.items()}, f

def parent_path(gid,round_no):
    if round_no==1:return PRIOR/'accepted'/'round_2'/f'pg{gid}.md'
    return LOOP/'accepted'/f'round_{round_no-1}'/f'pg{gid}.md'

def valid(text,url):
    lower=text.lower()
    return all(x.lower() in lower for x in REQUIRED) and url in text and 300<=len(text.split())<=700

def make_prompt(card,parent):
    return f'''Refine the following source-preserving reader companion. Preserve all source claims and source limits. Do not add any biographical, historical, scholarly, or factual claims beyond what appears in the existing companion and source card. Do not quote or closely copy the original source. Improve navigation, reader autonomy, term support, boundaries, and verification in 300-600 words.

Source card: title={card['title']}; author={card['author']}; family={card['family']}; canonical URL={card['url']}; preservation limit={card['adaptation_limit']}.

Existing companion:
{parent}

Output only the refined companion with these exact Markdown headings: ## Scan; ## Essential Terms; ## Use; ## Boundaries; ## Verify; ## Next Reading Step; ## Source and Limit. Under Source and Limit include {card['url']} and the exact sentence: This guide does not replace the original text.'''

def generate_one(item):
    card,round_no=item; gid=card['gutenberg_id']; parent=parent_path(gid,round_no).read_text(encoding='utf-8',errors='replace')
    parent_score,_,_=score(parent)
    client=OpenAI(api_key=os.environ.get('OPENAI_API_KEY'),base_url=os.environ.get('OPENAI_API_BASE'))
    for attempt in range(3):
        try:
            r=client.chat.completions.create(model=MODEL,messages=[{'role':'system','content':'You revise reader companions with strict source-preservation constraints.'},{'role':'user','content':make_prompt(card,parent)}],max_completion_tokens=1000)
            candidate=(r.choices[0].message.content or '').strip()
            if not valid(candidate,card['url']): raise ValueError('structural gate failed')
            cand_score,family_means,feat=score(candidate); delta=round(cand_score-parent_score,3)
            return {'id':gid,'title':card['title'],'parent_score':parent_score,'candidate_score':cand_score,'delta':delta,'accepted':delta>0,'candidate':candidate,'family_means':family_means,'features':feat,'status':'ok'}
        except Exception as e:
            if attempt==2:return {'id':gid,'title':card['title'],'status':'failed','error':str(e)[:160]}
            time.sleep(2**attempt)

def append_update(summary):
    if not UPDATES.exists(): UPDATES.write_text('# Workspace Improvement Updates\n\n',encoding='utf-8')
    line=(f"## Round {summary['round']}\n\nCandidates: {summary['candidates']}; accepted: {summary['accepted']} ({summary['acceptance_rate']:.1%}); rejected: {summary['rejected']}; failures: {summary['failures']}; mean accepted gain: {summary['mean_accepted_gain']:.3f}/4; cumulative accepted: {summary['cumulative_accepted']}. Stop check: {summary['stop_check']}.\n\n")
    with UPDATES.open('a',encoding='utf-8') as f:f.write(line)

def main():
    baseline={c['gutenberg_id']:score(parent_path(c['gutenberg_id'],1).read_text(encoding='utf-8',errors='replace'))[0] for c in CARDS}
    prior_state=json.loads((PRIOR/'loop_state.json').read_text(encoding='utf-8'))
    prior_summary=json.loads((PRIOR/'analysis'/'convergence_summary.json').read_text(encoding='utf-8'))
    state={'model':MODEL,'max_rounds':MAX_ROUNDS,'rounds':[],'stop_reason':None,'prior_loop':{'rounds_completed':len(prior_state['rounds']),'accepted_total':prior_summary['accepted_total'],'final_mean':prior_summary['final_mean'],'stop_reason':prior_summary['stop_reason']},'second_loop_baseline_mean':round(statistics.mean(baseline.values()),3)}
    (LOOP/'second_loop_baseline.json').write_text(json.dumps({'artifact_count':len(baseline),'mean_proxy':round(statistics.mean(baseline.values()),3),'prior_loop':state['prior_loop']},indent=2),encoding='utf-8')
    consecutive_small=0; cumulative=0
    for round_no in range(1,MAX_ROUNDS+1):
        round_dir=LOOP/'accepted'/f'round_{round_no}'; round_dir.mkdir(parents=True,exist_ok=True)
        records=[]
        with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            for i,r in enumerate(ex.map(generate_one,[(c,round_no) for c in CARDS]),1):
                records.append(r)
                if i%50==0:(LOOP/f'round_{round_no}_checkpoint.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
        accepted=[r for r in records if r.get('accepted')]; failed=[r for r in records if r.get('status')=='failed']; gains=[r['delta'] for r in accepted]
        for r in accepted:(round_dir/f"pg{r['id']}.md").write_text(r['candidate']+'\n',encoding='utf-8')
        # Persist non-accepted parents for next round so every work has a parent path.
        for card in CARDS:
            dest=round_dir/f"pg{card['gutenberg_id']}.md"
            if not dest.exists(): shutil.copy2(parent_path(card['gutenberg_id'],round_no),dest)
        cumulative+=len(accepted); mean_gain=statistics.mean(gains) if gains else 0.0; rate=len(accepted)/len(CARDS)
        if mean_gain<0.03: consecutive_small+=1
        else: consecutive_small=0
        stop='continue'
        if len(failed)/len(CARDS)>.05: stop='failure rate above 5%'
        elif rate<.02: stop='acceptance rate below 2%'
        elif consecutive_small>=2: stop='mean accepted gain below 0.03 for two consecutive rounds'
        elif round_no==MAX_ROUNDS: stop='four-round hard ceiling reached'
        summary={'round':round_no,'candidates':len(CARDS),'accepted':len(accepted),'rejected':len(CARDS)-len(accepted)-len(failed),'failures':len(failed),'acceptance_rate':rate,'mean_accepted_gain':round(mean_gain,3),'cumulative_accepted':cumulative,'stop_check':stop}
        (LOOP/f'round_{round_no}_records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8');(LOOP/f'round_{round_no}_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');append_update(summary);state['rounds'].append(summary)
        if stop!='continue': state['stop_reason']=stop; break
    (LOOP/'loop_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8');print(json.dumps(state,indent=2))
if __name__=='__main__': main()
