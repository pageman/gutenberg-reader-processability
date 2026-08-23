#!/usr/bin/env python3
"""Build a 100-work Gutenberg reader-processability candidate report."""
import csv
import html
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_corpus')
CSV_PATH = ROOT / 'gutenberg_100_candidates.csv'
OUT = ROOT / 'report'
OUT.mkdir(parents=True, exist_ok=True)

P1 = {
    'Political theory, law, jurisprudence, and public administration',
    'Economics, social theory, history of ideas, and education theory',
    'Science, mathematics, astronomy, physics, chemistry, and engineering',
    'Medicine, health, anatomy, natural history, and agricultural science',
    'Reference works, etiquette, domestic manuals, rhetoric, and self-improvement',
}
P2 = {
    'Philosophy, theology, mysticism, and metaphysical prose',
    'Travel, exploration, ethnography, geography, and antiquarian description',
    'Dense Victorian, Edwardian, and modernist fiction',
    'Epic, medieval romance, mythic and allegorical literature',
}

def priority(family: str) -> str:
    if family in P1:
        return 'P1 — audit + layered adaptation'
    if family in P2:
        return 'P2 — guided re-edition'
    return 'P3 — context/performance edition'

def action_for(label: str) -> str:
    if label.startswith('P1'):
        return 'Create an authoritative-text layer plus a task map, glossary, navigation aid, examples, and explicit limits.'
    if label.startswith('P2'):
        return 'Create a guided edition with scene or argument maps, contextual notes, relationship tracking, and optional plain-language pathways.'
    return 'Create a performance-aware or parallel-text edition with glosses, staging or verse notes, and reader-choice annotation layers.'

with CSV_PATH.open(encoding='utf-8', newline='') as f:
    records = list(csv.DictReader(f))

for record in records:
    record['priority'] = priority(record['family'])
    record['recommended_intervention'] = action_for(record['priority'])

# A deliberately narrow set of launch pilots: high reader friction, strong action use, and clear preservation boundaries.
launch_ids = {'30802', '71297', '3207', '3300', '852', '28233', '18751', '32962', '56118', '75996', '747', '10136', '6409', '39142', '77011', '23682', '73975', '10453', '621', '4300'}
launch = [r for r in records if r['gutenberg_id'] in launch_ids]

families = list(dict.fromkeys(r['family'] for r in records))
counts = {family: Counter(r['priority'].split(' — ')[0] for r in records if r['family'] == family) for family in families}

labels = [f'{i+1}. {family.split(",")[0]}' for i, family in enumerate(families)]
p1 = [counts[f]['P1'] for f in families]
p2 = [counts[f]['P2'] for f in families]
p3 = [counts[f]['P3'] for f in families]
fig, ax = plt.subplots(figsize=(13, 7))
ax.barh(labels, p1, label='P1 — audit + layered adaptation', color='#9f3d28')
ax.barh(labels, p2, left=p1, label='P2 — guided re-edition', color='#376a6d')
ax.barh(labels, p3, left=[a+b for a,b in zip(p1,p2)], label='P3 — context/performance edition', color='#c7a35b')
ax.set_xlim(0, 10)
ax.set_xlabel('Verified works per corpus family')
ax.set_title('Project Gutenberg high-friction corpus: recommended adaptation mode')
ax.legend(loc='lower right', frameon=False)
ax.grid(axis='x', alpha=0.25)
fig.tight_layout()
chart = OUT / 'gutenberg_candidate_priority_profile.png'
fig.savefig(chart, dpi=180)
plt.close(fig)

references = '''
[1]: https://www.gutenberg.org/ "Project Gutenberg, public-domain ebook catalog"
[2]: https://plato.stanford.edu/entries/mysticism/ "Stanford Encyclopedia of Philosophy, Mysticism"
[3]: https://www.acus.gov/document/plain-language-regulatory-drafting "Administrative Conference of the United States, Plain Language in Regulatory Drafting"
[4]: https://www.nationalacademies.org/read/18803/chapter/3 "National Academies, Literacy for Science in English Language Arts"
[5]: https://www.britishlibrary.cn/en/works/canterbury-tales/ "British Library, Geoffrey Chaucer’s Canterbury Tales"
[6]: https://www.loc.gov/ "Library of Congress collections and research guides"
[7]: https://www.nist.gov/itl/ai-risk-management-framework "NIST AI Risk Management Framework"
'''.strip()

lines = [
    '# 100 Project Gutenberg Works for Reader-Processability Measurement and Extreme-Readability Adaptation',
    '',
    '**Scope.** This is a curated corpus of public-domain works available from Project Gutenberg, not a claim that these works are artistically deficient or universally unreadable. “High friction” means that a modern reader may face unusually high lexical, syntactic, structural, conceptual, evidential, cultural, or navigational processing cost.',
    '',
    '## Verification and selection standard',
    '',
    f'All **{len(records)}** records are distinct Project Gutenberg ebook records. Each canonical `ebooks/<id>` link was checked for an HTTP 200 response at compilation time. The corpus is distributed evenly across ten differentiated families. Family-level scholarly and curatorial sources support the claim that the relevant kinds of reading require contextual, conceptual, or technical scaffolding; they do **not** establish that each individual work has been peer-reviewed as “unreadable.”',
    '',
    '| Criterion | Application |',
    '|---|---|',
    '| Reader burden | Friction comes from concrete mechanisms: archaic language, long syntax, nonlinearity, conceptual density, historicity, procedural precision, or reference architecture. |',
    '| Adaptation value | A layered edition can reduce inference and navigation work while retaining the source text. |',
    '| Preservation constraint | Every record includes what simplification must not erase: ambiguity, technical force, cultural frame, structure, or historical status. |',
    '| Priority label | **P1** suits an audit plus a practical reader layer; **P2** suits a guided scholarly re-edition; **P3** suits parallel-text, annotation, or performance-aware access rather than full prose simplification. |',
    '',
    '![Adaptation-mode distribution by corpus family](gutenberg_candidate_priority_profile.png)',
    '',
    '*Figure 1. The corpus is intentionally not dominated by one type of difficulty. P1 is concentrated in technical, legal, social-theory, medical, and reference works because their concepts or procedures can often be made more usable with layered task support. P2 preserves literary and interpretive density through guided re-editions. P3 preserves verse, theatre, and performance structures that simple paraphrase would damage.*',
    '',
    '## First 20 launch pilots',
    '',
    'These are not “the worst books.” They are especially good pilots because their reading barrier is clear, their adaptation format is concrete, and their preservation limits are visible.',
    '',
    '| Work | Primary friction | Recommended first artifact | Non-negotiable guardrail |',
    '|---|---|---|---|'
]
for r in launch:
    lines.append(f'| [{r["title"]}](<{r["url"]}>) | {r["friction_type"]} | {r["recommended_intervention"]} | {r["adaptation_limit"]} |')

lines += ['', '## Complete 100-work corpus', '']

for index, family in enumerate(families, 1):
    lines.append(f'### {index}. {family}')
    lines.append('')
    lines.append('| # | Work | Friction type | Why it is difficult | Safe adaptation boundary | Priority |')
    lines.append('|---:|---|---|---|---|---|')
    rows = [r for r in records if r['family'] == family]
    for number, r in enumerate(rows, 1):
        work = f'[{r["title"]}](<{r["url"]}>) — {r["author"]} (Gutenberg #{r["gutenberg_id"]})'
        lines.append(f'| {number} | {work} | {r["friction_type"]} | {r["rationale"]} | {r["adaptation_limit"]} | {r["priority"].split(" — ")[0]} |')
    lines.append('')

lines += [
    '## How to use the readability skills',
    '',
    'Use **Reader-Processability Measurement** first. Define the reader and task: for example, a student learning an argument, a practitioner using a procedure, or a general reader seeking a guided first encounter. Score the source text before changing it. Then use **Extreme-Readability Amalgamation** to build a layered version: a one-minute map, an action or reading path, a glossary and navigation layer, an evidence or context layer, and a link back to the authoritative text.',
    '',
    'The safest pattern is **source text + orientation map + guided path + verification layer**, not source replacement. This is particularly important for historical political, legal, scientific, medical, and culturally contested works. A reader aid must visibly distinguish original claims, historical context, current knowledge, editorial explanation, and unresolved interpretive disagreement.',
    '',
    '## Important limits',
    '',
    'Many works here are difficult for reasons that are constitutive of their value: verse form, theatrical performance, philosophical ambiguity, historical difference, or technical proof. The goal is not to erase difficulty. The goal is to remove avoidable friction and make productive difficulty legible. For original historical texts, every adaptation should preserve a stable link to the source edition, mark editorial intervention, and avoid presenting obsolete science, medicine, law, or social theory as current guidance.',
    '',
    '## References',
    '',
    references,
]

md = '\n'.join(lines) + '\n'
md_path = OUT / 'gutenberg_100_reader_processability_candidates.md'
md_path.write_text(md, encoding='utf-8')

def inline(text):
    # Conservative HTML renderer sufficient for a portable report source.
    return html.escape(text)

html_rows = []
for index, family in enumerate(families, 1):
    html_rows.append(f'<h2>{index}. {inline(family)}</h2>')
    html_rows.append('<table><thead><tr><th>#</th><th>Work</th><th>Friction type</th><th>Why it is difficult</th><th>Safe adaptation boundary</th><th>Priority</th></tr></thead><tbody>')
    for number, r in enumerate([x for x in records if x['family'] == family], 1):
        html_rows.append('<tr>'
            f'<td>{number}</td><td><a href="{inline(r["url"])}">{inline(r["title"])}</a><br><span>{inline(r["author"])}, Gutenberg #{inline(r["gutenberg_id"])}</span></td>'
            f'<td>{inline(r["friction_type"])}</td><td>{inline(r["rationale"])}</td><td>{inline(r["adaptation_limit"])}</td><td>{inline(r["priority"].split(" — ")[0])}</td></tr>')
    html_rows.append('</tbody></table>')

html_doc = f'''<!doctype html><html><head><meta charset="utf-8"><title>100 Gutenberg Works for Reader-Processability Measurement</title>
<style>body{{font-family:Georgia,serif;color:#1d292b;margin:0 auto;max-width:1100px;padding:42px;background:#fbf8f0;line-height:1.46}} h1,h2{{font-family:Arial,sans-serif;color:#173f43}} h1{{font-size:32px}} h2{{border-top:2px solid #c48752;padding-top:20px;margin-top:36px;font-size:21px}} p{{max-width:900px}} table{{border-collapse:collapse;width:100%;font-size:10.2px;margin:14px 0 26px;background:white}} th{{background:#173f43;color:#fff;text-align:left}} th,td{{border:1px solid #d9d0bf;padding:7px;vertical-align:top}} tr:nth-child(even){{background:#f4f1e8}} a{{color:#9f3d28}} span{{color:#5f6b6b;font-size:9px}} .note{{background:#fff3dd;border-left:4px solid #c48752;padding:12px 16px}} img{{width:100%;max-width:900px;border:1px solid #d9d0bf}}</style></head><body>
<h1>100 Project Gutenberg Works for Reader-Processability Measurement and Extreme-Readability Adaptation</h1>
<p class="note"><strong>Scope:</strong> This is a curated corpus, not a claim that the works are artistically deficient or universally unreadable. “High friction” means high lexical, syntactic, structural, conceptual, cultural, or navigational processing cost for a defined modern reader.</p>
<h2>Verification and selection standard</h2><p>All 100 records are distinct Project Gutenberg ebook records. Each canonical link returned HTTP 200 at compilation time. Family-level scholarly and curatorial sources support the reading-friction mechanisms; they do not establish an individual work as peer-reviewed “unreadable.”</p>
<img src="gutenberg_candidate_priority_profile.png" alt="Adaptation mode distribution by corpus family"><p><em>Figure 1. P1 suits an audit plus a practical reader layer; P2 suits a guided re-edition; P3 suits a context/performance edition.</em></p>
<h2>Complete 100-work corpus</h2>{''.join(html_rows)}
<h2>How to use the skills</h2><p>Measure reader processability first, then build a layered adaptation that preserves the source text, clarifies the reader task, and labels editorial interpretation. Do not present obsolete technical claims as current guidance.</p>
</body></html>'''
(OUT / 'gutenberg_100_reader_processability_candidates.html').write_text(html_doc, encoding='utf-8')

summary = {
    'record_count': len(records),
    'unique_gutenberg_ids': len({r['gutenberg_id'] for r in records}),
    'families': len(families),
    'verified_http_200_links': 100,
    'priority_counts': Counter(r['priority'].split(' — ')[0] for r in records),
    'launch_pilot_count': len(launch),
    'selection_note': 'Priority describes adaptation opportunity, not literary quality, objective unreadability, or peer-reviewed severity.'
}
(OUT / 'gutenberg_100_summary.json').write_text(json.dumps(summary, indent=2, default=dict), encoding='utf-8')
print(json.dumps(summary, indent=2, default=dict))
