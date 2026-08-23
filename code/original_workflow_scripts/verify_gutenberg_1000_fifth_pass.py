#!/usr/bin/env python3
import json
from pathlib import Path
ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet'); INT=ROOT/'intermediates'/'source_critical'; SCORES=ROOT/'scores'/'reader_processability_scores_5272.jsonl'
files=list(INT.glob('pg*.md')); errors=[]
for p in files:
 s=p.read_text(encoding='utf-8',errors='replace').lower(); required=['source position','context before interpretation','terms to unpack','interpretation boundary','verification step','next reading action','this guide does not replace the original text.','gutenberg.org/ebooks/']
 if not all(x in s for x in required):errors.append(p.name)
rows=[json.loads(x) for x in SCORES.read_text(encoding='utf-8').splitlines() if x.strip()]; fifth=[r for r in rows if r['variant']=='source_critical']
payload={'fifth_companions':len(files),'valid_fifth_companions':len(files)-len(errors),'fifth_score_records':len(fifth),'total_score_records':len(rows),'errors':errors[:20],'passed':len(files)==1000 and len(errors)==0 and len(fifth)==1000 and len(rows)==5272}
(ROOT/'fifth_pass_independent_verification.json').write_text(json.dumps(payload,indent=2),encoding='utf-8');print(json.dumps(payload,indent=2))
if not payload['passed']:raise SystemExit(1)
