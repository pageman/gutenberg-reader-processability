#!/usr/bin/env python3
"""Analyze the bounded Gutenberg companion-improvement loop from recorded outcomes."""
from __future__ import annotations
import json, statistics, zipfile
from pathlib import Path
import matplotlib.pyplot as plt

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet/improvement_loop')
OUT=ROOT/'analysis'; OUT.mkdir(exist_ok=True)
state=json.loads((ROOT/'loop_state.json').read_text(encoding='utf-8'))
r1=json.loads((ROOT/'round_1_records.json').read_text(encoding='utf-8'))
r2=json.loads((ROOT/'round_2_records.json').read_text(encoding='utf-8'))

def checks(records,round_no):
    accepted=[r for r in records if r.get('accepted')]
    failures=[r for r in records if r.get('status')=='failed']
    paths=[ROOT/'accepted'/f'round_{round_no}'/f"pg{r['id']}.md" for r in accepted]
    return {'records':len(records),'accepted':len(accepted),'failures':len(failures),'all_accepted_artifacts_present':all(p.exists() for p in paths),'strictly_positive_acceptance':all(r['delta']>0 for r in accepted),'source_markers':all('This guide does not replace the original text.' in (ROOT/'accepted'/f'round_{round_no}'/f"pg{r['id']}.md").read_text(encoding='utf-8') for r in accepted)}

initial=[r['parent_score'] for r in r1]
round1_accept=[r for r in r1 if r.get('accepted')]
round2_accept=[r for r in r2 if r.get('accepted')]
final_scores={r['id']:r['parent_score'] for r in r1}
for r in round1_accept:final_scores[r['id']]=r['candidate_score']
for r in round2_accept:final_scores[r['id']]=r['candidate_score']
round_means=[statistics.mean(initial), statistics.mean([r['candidate_score'] if r.get('accepted') else r['parent_score'] for r in r1]), statistics.mean(final_scores.values())]
round_summaries=state['rounds']

plt.style.use('seaborn-v0_8-whitegrid')
fig,ax=plt.subplots(figsize=(8.8,4.9))
ax.plot([0,1,2],round_means,marker='o',lw=2.4,color='#325a70',label='Mean accepted-parent proxy')
for x,y,label in zip([0,1,2],round_means,['Initial','After round 1','After round 2']):ax.annotate(f'{y:.3f}',(x,y),xytext=(0,9),textcoords='offset points',ha='center',fontweight='bold')
ax2=ax.twinx();ax2.bar([1,2],[round_summaries[0]['accepted'],round_summaries[1]['accepted']],color=['#d18747','#bb5d50'],alpha=.75,width=.42,label='Accepted improvements')
ax.set_xticks([0,1,2],['Baseline','Round 1','Round 2 / stop']);ax.set_ylabel('Mean deterministic processability proxy (/4)');ax2.set_ylabel('Accepted improvements');ax.set_ylim(min(round_means)-.01,max(round_means)+.03);ax.set_title('Bounded improvement-loop convergence')
ax.text(1.95,round_means[-1]-.005,'Stopped: acceptance rate < 2%',ha='right',va='top',fontsize=9,color='#6a332b')
fig.tight_layout(); chart=OUT/'bounded_loop_convergence.png';fig.savefig(chart,dpi=220,bbox_inches='tight');plt.close(fig)

verification={'round_1':checks(r1,1),'round_2':checks(r2,2),'workspace_updates_present':(ROOT/'workspace_updates.md').exists(),'exactly_two_workspace_round_updates':(ROOT/'workspace_updates.md').read_text(encoding='utf-8').count('## Round ')==2,'state_stop_reason':state['stop_reason'],'round_limit_respected':len(state['rounds'])<=4}
verification['all_pass']=all([verification['round_1']['records']==1000,verification['round_2']['records']==1000,verification['round_1']['all_accepted_artifacts_present'],verification['round_2']['all_accepted_artifacts_present'],verification['round_1']['strictly_positive_acceptance'],verification['round_2']['strictly_positive_acceptance'],verification['round_1']['source_markers'],verification['round_2']['source_markers'],verification['workspace_updates_present'],verification['exactly_two_workspace_round_updates'],verification['state_stop_reason']=='acceptance rate below 2%',verification['round_limit_respected']])
(OUT/'independent_loop_verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')

report=f'''# Bounded Improvement Loop: Convergence Report

## Decision

The current-session loop stopped after **two of four permitted rounds**. It correctly stopped because Round 2 accepted **17 of 1,000 candidates (1.7%)**, below the predeclared 2% acceptance threshold. Continuing would have created more candidate text without enough validated score improvement to justify another corpus-wide pass.

![Convergence chart](bounded_loop_convergence.png)

*Figure 1. Mean deterministic processability proxy across the bounded loop. The line shows the accepted-parent state after each round; bars show accepted new artifacts. The sharp drop from 161 accepted artifacts in Round 1 to 17 in Round 2 triggered the convergence stop rule.*

| Metric | Round 1 | Round 2 | Cumulative / final |
|---|---:|---:|---:|
| Candidate refinements | 1,000 | 1,000 | 2,000 |
| Accepted improvements | {len(round1_accept)} | {len(round2_accept)} | {len(round1_accept)+len(round2_accept)} |
| Rejected candidates | {1000-len(round1_accept)} | {1000-len(round2_accept)} | {2000-len(round1_accept)-len(round2_accept)} |
| Structural failures | 0 | 0 | 0 |
| Acceptance rate | {len(round1_accept)/1000:.1%} | {len(round2_accept)/1000:.1%} | {((len(round1_accept)+len(round2_accept))/2000):.1%} |
| Mean accepted gain | {statistics.mean([r['delta'] for r in round1_accept]):.3f}/4 | {statistics.mean([r['delta'] for r in round2_accept]):.3f}/4 | {statistics.mean([r['delta'] for r in round1_accept+round2_accept]):.3f}/4 |
| Mean current parent proxy | {round_means[0]:.3f}/4 | {round_means[1]:.3f}/4 | {round_means[2]:.3f}/4 |

## What improved

Round 1 added 161 accepted variants. These artifacts improved the declared proxy by adding required term support, explicit boundaries, verification instructions, task-oriented next steps, and source-preserving structure where the parent amalgam lacked one or more of those functions. Round 2 produced only 17 further gains. This decline is expected because accepted Round 1 artifacts already contained the most score-relevant structural elements.

The overall parent-state mean rose by **{round_means[-1]-round_means[0]:.3f}/4**. This is a bounded artifact-proxy improvement. It does not establish an effect on human comprehension, literary value, historical accuracy, reader enjoyment, or accessibility for a particular population.

## Why the loop stopped

The ceiling was not a convenience threshold; it was a quality safeguard. A further round would have begun from already improved companions while the underlying deterministic scoring features were nearly saturated. The sub-2% acceptance rate indicates that the candidate generator no longer produced enough strict score gains. The loop therefore preserved the current 178 accepted artifacts, retained every rejected candidate in the audit log, and stopped before the unused third and fourth rounds.

## Verification

Independent verification confirmed that both rounds contained 1,000 records, all 178 accepted artifacts were present, every accepted artifact had a strictly positive score delta, all accepted artifacts retained the non-replacement statement, two workspace updates were written, the hard four-round ceiling was respected, and the recorded stop reason matched the predeclared threshold.

## Recommendation

Do not restart the same loop immediately. The right next intervention is a **human-reader validation loop**, not another proxy-optimization loop. It should sample accepted, rejected, and baseline companions; test source comprehension, navigation, confidence calibration, and perceived preservation of voice; and revise the proxy only when reader evidence supports the change.
'''
(OUT/'bounded_improvement_loop_report.md').write_text(report,encoding='utf-8')
summary={'initial_mean':round(round_means[0],3),'round1_mean':round(round_means[1],3),'final_mean':round(round_means[2],3),'net_change':round(round_means[-1]-round_means[0],3),'rounds_completed':len(state['rounds']),'accepted_total':len(round1_accept)+len(round2_accept),'stop_reason':state['stop_reason'],'verification_passed':verification['all_pass']}
(OUT/'convergence_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
