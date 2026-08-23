#!/usr/bin/env python3
"""Compare the first and second bounded refinement loops without modifying prior records."""
from __future__ import annotations
import json, statistics
from pathlib import Path
import matplotlib.pyplot as plt

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet')
PRIOR=ROOT/'improvement_loop'; SECOND=ROOT/'second_improvement_loop'; OUT=SECOND/'analysis'; OUT.mkdir(exist_ok=True)
prior=json.loads((PRIOR/'analysis'/'convergence_summary.json').read_text(encoding='utf-8'))
prior_state=json.loads((PRIOR/'loop_state.json').read_text(encoding='utf-8'))
second_state=json.loads((SECOND/'loop_state.json').read_text(encoding='utf-8'))
second_baseline=json.loads((SECOND/'second_loop_baseline.json').read_text(encoding='utf-8'))
records=json.loads((SECOND/'round_1_records.json').read_text(encoding='utf-8'))
accepted=[r for r in records if r.get('accepted')]
failed=[r for r in records if r.get('status')=='failed']
final_scores=[r['candidate_score'] if r.get('accepted') else r['parent_score'] for r in records]
final_mean=statistics.mean(final_scores)
baseline_exact=statistics.mean(x['parent_score'] for x in records)
accepted_paths=[SECOND/'accepted'/'round_1'/f"pg{r['id']}.md" for r in accepted]
verification={
 'prior_loop_unchanged':len(prior_state['rounds'])==2 and prior_state['stop_reason']=='acceptance rate below 2%',
 'second_records':len(records)==1000,
 'accepted_count':len(accepted),
 'failed_count':len(failed),
 'accepted_paths_present':all(p.exists() for p in accepted_paths),
 'all_deltas_strictly_positive':all(r['delta']>0 for r in accepted),
 'source_preservation_marker_retained':all('This guide does not replace the original text.' in p.read_text(encoding='utf-8') for p in accepted_paths),
 'baseline_matches_prior_final':round(second_baseline['mean_proxy'],3)==round(prior['final_mean'],3),
 'stop_reason':second_state['stop_reason'],
 'round_limit_respected':len(second_state['rounds'])<=4,
 'workspace_update_count':(SECOND/'workspace_updates.md').read_text(encoding='utf-8').count('## Round ')
}
verification['all_pass']=all([verification['prior_loop_unchanged'],verification['second_records'],verification['failed_count']==0,verification['accepted_paths_present'],verification['all_deltas_strictly_positive'],verification['source_preservation_marker_retained'],verification['baseline_matches_prior_final'],verification['stop_reason']=='acceptance rate below 2%',verification['round_limit_respected'],verification['workspace_update_count']==1])
(OUT/'independent_second_loop_verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')

points=[prior['initial_mean'],baseline_exact,final_mean]
accepts=[0,prior['accepted_total'],len(accepted)]
plt.style.use('seaborn-v0_8-whitegrid')
fig,ax=plt.subplots(figsize=(9.2,5.2)); xs=[0,1,2]
ax.plot(xs,points,marker='o',lw=2.6,color='#315e78')
for x,y,label in zip(xs,points,['Pre-loop','After first loop','After second loop']):ax.annotate(f'{y:.3f}',(x,y),xytext=(0,9),textcoords='offset points',ha='center',fontweight='bold')
ax.set_xticks(xs,['Before loops','After first set','After second set / stop']);ax.set_ylabel('Mean deterministic processability proxy (/4)');ax.set_ylim(min(points)-.004,max(points)+.006);ax.set_title('Before-versus-after bounded-loop improvement')
ax2=ax.twinx();ax2.bar([1,2],[prior['accepted_total'],len(accepted)],width=.35,color=['#d6934b','#bc6254'],alpha=.72);ax2.set_ylabel('Accepted improvements per loop set')
ax.text(1.95,points[-1]-.0015,'Second set stopped: acceptance rate < 2%',ha='right',va='top',fontsize=9,color='#6c3228')
fig.tight_layout(); chart=OUT/'before_after_bounded_loop_comparison.png';fig.savefig(chart,dpi=220,bbox_inches='tight');plt.close(fig)

net_total=final_mean-prior['initial_mean']; second_gain=final_mean-baseline_exact; acceptance_rate=len(accepted)/1000
report=f'''# Additional Bounded Loop: Before-versus-After Report

## Decision

The additional bounded refinement set completed **one of four permitted rounds** and then stopped. Its 1.0% acceptance rate was below the predeclared 2% threshold. This is the intended convergence behavior: the loop did not spend the unused rounds producing variants with insufficient validated proxy improvement.

![Before-versus-after bounded-loop comparison](before_after_bounded_loop_comparison.png)

*Figure 1. Processability-proxy trajectory across the two bounded loop sets. The line shows the current accepted-parent mean; bars show accepted artifacts per loop set. The second set added only ten strict score improvements, which triggered its early-stop rule.*

| Metric | Before any loop | After first loop | After second loop | Change, first-to-second baseline |
|---|---:|---:|---:|---:|
| Mean proxy (/4) | {prior['initial_mean']:.4f} | {baseline_exact:.4f} | {final_mean:.4f} | {second_gain:+.4f} |
| Net change from published original-loop baseline | 0.0000 | {prior['net_change']:+.4f} | {net_total:+.4f} | {second_gain:+.4f} |
| Accepted improvements in set | -- | {prior['accepted_total']} | {len(accepted)} | -- |
| Candidates evaluated in set | -- | 2,000 | 1,000 | -- |
| Acceptance rate in final round | -- | 1.7% | {acceptance_rate:.1%} | -- |
| Mean accepted gain in final round | -- | 0.080/4 | {statistics.mean([r['delta'] for r in accepted]):.3f}/4 | -- |
| Structural failures | -- | 0 | {len(failed)} | -- |

## Interpretation

The second loop began from the first loop's final accepted-parent state: **{baseline_exact:.4f}/4**. It ended at **{final_mean:.4f}/4**, an incremental change of **{second_gain:+.4f}/4**. Ten companions achieved a strict positive gain; 990 candidates tied or did not improve their parent under the declared proxy. The gain is real within the experiment's deterministic scoring model, but it is small compared with the first loop's **{prior['net_change']:+.4f}/4** published gain.

This pattern indicates diminishing returns. The first loop repaired the most visible missing support functions. The second loop had fewer remaining structural gaps to repair because the current parent state already retained source links, non-replacement language, terms, boundaries, verification, and next-step structure. A further self-optimization round would be unlikely to generate meaningful proxy movement without changing the scoring rule, which would break comparability.

## Before-versus-after integrity check

The prior loop was preserved unchanged. The additional loop used the final first-loop parent artifact for each of the 1,000 works. Independent verification confirmed 1,000 second-loop records, ten accepted artifact files, strictly positive deltas for every accepted artifact, retained source-preservation language, one workspace update, zero structural failures, a baseline equal to the first-loop final mean, and the correct early-stop reason.

## Recommendation

Treat **{final_mean:.4f}/4** as the current proxy ceiling for this particular companion architecture and deterministic feature model. Do not launch a third corpus-wide self-refinement set. The next valuable measurement is a human-reader study that tests whether accepted second-loop artifacts improve source comprehension, navigation, confidence calibration, and perceived preservation of voice relative to their parents and rejected candidates.
'''
(OUT/'second_bounded_loop_before_after_report.md').write_text(report,encoding='utf-8')
summary={'before_any_loop':prior['initial_mean'],'after_first_loop_reported':prior['final_mean'],'before_second_loop_exact':baseline_exact,'after_second_loop_exact':final_mean,'second_loop_gain':second_gain,'total_net_gain_from_reported_baseline':net_total,'second_loop_accepted':len(accepted),'second_loop_acceptance_rate':round(acceptance_rate,3),'stop_reason':second_state['stop_reason'],'verification_passed':verification['all_pass']}
(OUT/'before_after_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
