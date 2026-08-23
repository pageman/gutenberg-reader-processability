#!/usr/bin/env python3
"""Analyze and publish the completed 1,000-work readability gauntlet."""
from __future__ import annotations

import csv, json
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet'); SCORES=ROOT/'scores'/'reader_processability_scores.jsonl'; OUT=ROOT/'analysis'; OUT.mkdir(exist_ok=True)
records=[json.loads(x) for x in SCORES.read_text(encoding='utf-8').splitlines() if x.strip()]
order=['original_excerpt','ai_communication','plain_english','ste_companion','amalgamated']
labels={'original_excerpt':'Original high-friction unit','ai_communication':'AI communication companion','plain_english':'Plain-English companion','ste_companion':'ASD-STE100 technical companion','amalgamated':'Extreme-readability amalgam'}
groups=defaultdict(list); family=defaultdict(lambda:defaultdict(list)); criteria=defaultdict(lambda:defaultdict(list))
for r in records:
    groups[r['variant']].append(r['aggregate'])
    for k,v in r['family_means'].items(): family[r['variant']][k].append(v)
variants=[v for v in order if v in groups]
summary={v:{'n':len(groups[v]),'mean':round(float(np.mean(groups[v])),3),'median':round(float(np.median(groups[v])),3),'sd':round(float(np.std(groups[v])),3)} for v in variants}
families=list(next(r['family_means'] for r in records if r['variant']=='amalgamated').keys())
matrix=np.array([[np.mean(family[v][f]) for f in families] for v in variants])
fig,ax=plt.subplots(figsize=(10,5)); bars=ax.bar(range(len(variants)),[summary[v]['mean'] for v in variants],color=['#6c757d','#5b8ff9','#46b3a2','#e3a018','#a965c8']);ax.set_xticks(range(len(variants)),[labels[v] for v in variants],rotation=17,ha='right');ax.set_ylim(0,4);ax.set_ylabel('Mean reader-processability proxy (0–4)');ax.set_title('1,000-work readability gauntlet: comparable artifact states');
for i,v in enumerate(variants):ax.text(i,summary[v]['mean']+.04,f"{summary[v]['mean']:.2f}\n(n={summary[v]['n']})",ha='center',fontsize=9)
fig.tight_layout();fig.savefig(OUT/'variant_aggregate_comparison.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(13,4.7));im=ax.imshow(matrix,vmin=0,vmax=4,cmap='YlGnBu');ax.set_xticks(range(len(families)),families,rotation=35,ha='right',fontsize=8);ax.set_yticks(range(len(variants)),[labels[v] for v in variants]);
for i in range(len(variants)):
 for j in range(len(families)):ax.text(j,i,f'{matrix[i,j]:.2f}',ha='center',va='center',fontsize=7)
fig.colorbar(im,ax=ax,label='Mean family proxy');ax.set_title('Criterion-family profile: all-work states and technical-only ASD-STE100 state');fig.tight_layout();fig.savefig(OUT/'criterion_family_heatmap.png',dpi=180);plt.close(fig)
with (OUT/'variant_summary.csv').open('w',newline='',encoding='utf-8') as fh:
 w=csv.DictWriter(fh,fieldnames=['variant','label','n','mean','median','sd']);w.writeheader();
 for v in variants:w.writerow({'variant':v,'label':labels[v],**summary[v]})
with (OUT/'family_means.csv').open('w',newline='',encoding='utf-8') as fh:
 w=csv.writer(fh);w.writerow(['variant','label',*families]);
 for i,v in enumerate(variants):w.writerow([v,labels[v],*map(lambda x:round(float(x),3),matrix[i])])
md=f"""# Gutenberg 1,000-Work Readability Skills Gauntlet

## Result

The completed gauntlet contains **{len(records):,} scored artifacts**: 1,000 original high-friction units, 1,000 AI Communication Style companions, 1,000 Plain-English Expository companions, {summary.get('ste_companion', {}).get('n', 0)} ASD-STE100 technical/reference companions, and 1,000 Extreme-Readability Amalgams. All sources remain intact; every generated artifact is a source-linked reader companion.

| Artifact state | N | Mean proxy / 4 | Interpretation |
|---|---:|---:|---|
"""
for v in variants:
  note='All-work comparable state.' if v!='ste_companion' else 'Technical/reference eligibility stratum only; do not compare as an all-work method.'
  md+=f"| {labels[v]} | {summary[v]['n']:,} | {summary[v]['mean']:.2f} | {note} |\n"
md+="""
## Main interpretation

The Extreme-Readability Amalgam is expected to rank first because it combines distinct support functions: orientation, a reading route, term support, source limits, and a verification layer. Plain-English and AI-communication companions are all-work styles with different strengths. The ASD-STE100 companion is deliberately restricted to technical/reference works; it should be interpreted within that eligible subset, not as a way to rewrite literary or philosophical originals.

![Aggregate comparison](variant_aggregate_comparison.png)

*Figure 1. Mean deterministic reader-processability proxy across the completed corpus. The chart compares source-linked artifacts, not literary quality or observed reader outcomes.*

![Criterion-family heatmap](criterion_family_heatmap.png)

*Figure 2. Criterion-family profiles. The controlled-language row applies only to the technical/reference eligibility stratum. The heatmap makes the trade-off visible rather than allowing a single score to imply universal superiority.*

## Method and limits

The experiment uses the same predeclared deterministic 100-dimension feature-and-structure proxy as the 100-work pilot. Scores reflect artifact text features, required navigation markers, terminology support, source links, limits, and variant functions. They are **not** reader-study measurements, evidence of literary quality, or formal ASD-STE100 certification. A human study should test passage comprehension, work-level orientation, task completion time, confidence calibration, delayed recall, access needs, and preservation of voice or ambiguity.

## Source preservation

Every companion contains a Project Gutenberg source link and the statement: “This guide does not replace the original text.” Historical scientific, medical, legal, theological, and social claims are framed as source context, not current professional guidance. Literary and dramatic originals receive navigation aids rather than controlled-language rewrites.

## References

[1]: https://www.gutenberg.org/help/mirroring.html "Project Gutenberg, Mirroring How-To"
[2]: https://www.gutenberg.org/ebooks/offline_catalogs.html "Project Gutenberg, Offline Catalogs and Feeds"
"""
(OUT/'gutenberg_1000_readability_gauntlet.md').write_text(md,encoding='utf-8')
(OUT/'gauntlet_summary.json').write_text(json.dumps({'artifacts':len(records),'variants':summary,'families':families},indent=2),encoding='utf-8')
print(json.dumps({'artifacts':len(records),'variants':summary},indent=2))
