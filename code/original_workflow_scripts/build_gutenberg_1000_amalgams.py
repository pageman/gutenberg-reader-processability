#!/usr/bin/env python3
"""Build source-preserving Scan–Use–Verify amalgams from validated intermediate guides."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet')
CARDS = ROOT / 'baseline' / 'source_cards.json'
INT = ROOT / 'intermediates'
OUT = INT / 'amalgamated'


def text(card, variant):
    return (INT / variant / f"pg{card['gutenberg_id']}.md").read_text(encoding='utf-8', errors='replace').strip()

def clean(value):
    value = re.sub(r'(?m)^#{1,6}\s*', '', value)
    value = re.sub(r'\n{3,}', '\n\n', value)
    return value.strip()

def clip(value, words):
    tokens = value.split()
    return ' '.join(tokens[:words]).strip()

def section_after(value, labels):
    lines=value.splitlines(); collected=[]; active=False
    for line in lines:
        normalized=re.sub(r'[#*:]+','',line).strip().lower()
        if any(label in normalized for label in labels):
            active=True; continue
        if active and (line.startswith('#') or (line.startswith('**') and line.endswith('**'))):
            break
        if active: collected.append(line)
    return clean('\n'.join(collected))

def main():
    cards=json.loads(CARDS.read_text(encoding='utf-8')); OUT.mkdir(parents=True,exist_ok=True); results=[]
    for card in cards:
        ai=text(card,'ai_communication'); plain=text(card,'plain_english')
        ste=text(card,'ste') if card['ste_eligible'] else ''
        scan=section_after(plain,['start here','what the work is doing']) or clip(plain,125)
        use=section_after(ai,['reading route','what to notice','next step']) or clip(ai,160)
        verify=section_after(ai,['evidence and limits']) or section_after(plain,['hard parts']) or clip(ai,95)
        technical=''
        if ste:
            technical=section_after(ste,['read in this order','terms to check']) or clip(ste,100)
        body=f"# {card['title']} — Layered Reading Companion\n\n## Scan\n{clip(scan,130)}\n\n## Use\n{clip(use,175)}\n"
        if technical: body+=f"\n## Technical Reading Step\n{clip(technical,115)}\n"
        body+=f"\n## Verify\n{clip(verify,115)}\n\n## Source and Limit\nSource: {card['url']}\n\nThis guide does not replace the original text. {card['adaptation_limit']}\n"
        path=OUT/f"pg{card['gutenberg_id']}.md"; path.write_text(body,encoding='utf-8')
        results.append({'gutenberg_id':card['gutenberg_id'],'ste_used':bool(ste),'word_count':len(body.split()),'path':str(path)})
    summary={'amalgams':len(results),'ste_supported_amalgams':sum(x['ste_used'] for x in results),'minimum_words':min(x['word_count'] for x in results),'maximum_words':max(x['word_count'] for x in results)}
    (ROOT/'amalgam_generation_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    (ROOT/'amalgam_generation_manifest.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
