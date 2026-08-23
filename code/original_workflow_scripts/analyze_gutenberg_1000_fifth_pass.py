#!/usr/bin/env python3
from __future__ import annotations
import csv,json
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet'); IN=ROOT/'scores'/'reader_processability_scores_5272.jsonl'; OUT=ROOT/'fifth_pass_analysis';OUT.mkdir(exist_ok=True)
rows=[json.loads(x) for x in IN.read_text(encoding='utf-8').splitlines() if x.strip()]
order=['original_excerpt','ai_communication','plain_english','source_critical','ste_companion','amalgamated'];label={'original_excerpt':'Original high-friction unit','ai_communication':'AI communication companion','plain_english':'Plain-English companion','source_critical':'Reader-context companion','ste_companion':'ASD-STE100 technical companion','amalgamated':'Extreme-readability amalgam'}
g=defaultdict(list);fam=defaultdict(lambda:defaultdict(list))
for r in rows:
 g[r['variant']].append(r['aggregate'])
 for k,v in r['family_means'].items():fam[r['variant']][k].append(v)
variants=[v for v in order if v in g];summary={v:{'n':len(g[v]),'mean':round(float(np.mean(g[v])),3),'median':round(float(np.median(g[v])),3),'sd':round(float(np.std(g[v])),3)} for v in variants};families=list(rows[0]['family_means'].keys());mat=np.array([[np.mean(fam[v][f]) for f in families] for v in variants])
fig,ax=plt.subplots(figsize=(11,5));colors=['#6c757d','#5b8ff9','#46b3a2','#cf7b3c','#e3a018','#a965c8'];ax.bar(range(len(variants)),[summary[v]['mean'] for v in variants],color=colors);ax.set_xticks(range(len(variants)),[label[v] for v in variants],rotation=18,ha='right');ax.set_ylim(0,4);ax.set_ylabel('Mean reader-processability proxy (0–4)');ax.set_title('1,000-work gauntlet after the source-critical fifth pass');
for i,v in enumerate(variants):ax.text(i,summary[v]['mean']+.04,f"{summary[v]['mean']:.2f}\n(n={summary[v]['n']})",ha='center',fontsize=9)
fig.tight_layout();fig.savefig(OUT/'expanded_variant_comparison.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(13,5.3));im=ax.imshow(mat,vmin=0,vmax=4,cmap='YlGnBu');ax.set_xticks(range(len(families)),families,rotation=35,ha='right',fontsize=8);ax.set_yticks(range(len(variants)),[label[v] for v in variants]);
for i in range(len(variants)):
 for j in range(len(families)):ax.text(j,i,f'{mat[i,j]:.2f}',ha='center',va='center',fontsize=7)
fig.colorbar(im,ax=ax,label='Mean family proxy');ax.set_title('Criterion-family profiles after the fifth pass');fig.tight_layout();fig.savefig(OUT/'expanded_criterion_heatmap.png',dpi=180);plt.close(fig)
with (OUT/'expanded_variant_summary.csv').open('w',newline='',encoding='utf-8') as fh:
 w=csv.DictWriter(fh,fieldnames=['variant','label','n','mean','median','sd']);w.writeheader();[w.writerow({'variant':v,'label':label[v],**summary[v]}) for v in variants]
with (OUT/'expanded_family_means.csv').open('w',newline='',encoding='utf-8') as fh:
 w=csv.writer(fh);w.writerow(['variant','label',*families]);[w.writerow([v,label[v],*map(lambda x:round(float(x),3),mat[i])]) for i,v in enumerate(variants)]
md=f"""# Gutenberg 1,000-Work Readability Gauntlet: Fifth-Pass Expansion

## What changed

The experiment now contains **{len(rows):,} scored artifacts**. The new pass adds 1,000 Reader-Context and Source-Critical Companions. This companion is not a second plain-language rewrite. It helps a reader distinguish source voice from contextual support, unpack entry-blocking terms, recognize interpretation boundaries, and verify guidance against the original.

| Artifact state | N | Mean proxy / 4 | Proper interpretation |
|---|---:|---:|---|
"""
for v in variants:
 note='All-work comparable state.' if v!='ste_companion' else 'Technical/reference eligibility stratum only.'
 if v=='source_critical':note='All-work comparable state; optimized for provenance, boundaries, and verification.'
 md+=f"| {label[v]} | {summary[v]['n']:,} | {summary[v]['mean']:.2f} | {note} |\n"
md+="""
## Result and interpretation

The new Reader-Context companion is a different editorial intervention. It should be used when a reader needs help identifying what is source text, what is contextual framing, what key terms need unpacking, and which claims must be checked in the original. Its score should not be interpreted as a replacement for the layered amalgam, which remains designed to provide the broadest combined reading route.

![Expanded aggregate comparison](expanded_variant_comparison.png)

*Figure 1. Mean deterministic reader-processability proxy after the fifth pass. The new companion adds source criticism and interpretation boundaries. It is not designed to make all source forms sound contemporary.*

![Expanded criterion heatmap](expanded_criterion_heatmap.png)

*Figure 2. Criterion-family profile after the fifth pass. The source-critical companion’s intended contribution is most visible in evidential processability, conceptual modeling, and task support. The ASD-STE100 row applies only to technical/reference works.*

## Limits

All scores remain deterministic, feature-and-structure proxies. They are not observed reader comprehension, user-study outcomes, literary-quality judgments, or formal controlled-language certification. The new generated guides cite their source URL and explicitly state that they do not replace the original text.
"""
(OUT/'gutenberg_1000_fifth_pass_report.md').write_text(md,encoding='utf-8');(OUT/'expanded_summary.json').write_text(json.dumps({'artifacts':len(rows),'variants':summary,'families':families},indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
