#!/usr/bin/env python3
from pathlib import Path
import markdown
ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet/fifth_pass_analysis');EXP=ROOT/'export';EXP.mkdir(exist_ok=True)
md=(ROOT/'gutenberg_1000_fifth_pass_report.md').read_text(encoding='utf-8');body=markdown.markdown(md,extensions=['tables','fenced_code'])
style='''<style>body{font-family:Georgia,serif;color:#1d2630;line-height:1.46;max-width:900px;margin:30px auto;padding:0 28px}h1,h2{font-family:Arial,sans-serif;color:#17324d}h1{font-size:32px;border-bottom:4px solid #cf7b3c;padding-bottom:12px}h2{margin-top:30px;font-size:22px}table{border-collapse:collapse;width:100%;font-size:12px;margin:18px 0}th{background:#17324d;color:white}td,th{padding:8px;border:1px solid #cbd5e1;text-align:left}tr:nth-child(even){background:#f4f7f9}img{max-width:100%;border:1px solid #cbd5e1;margin:12px 0}</style>'''
(EXP/'gutenberg_1000_fifth_pass_report.html').write_text(f'<!doctype html><html><head><meta charset="utf-8">{style}</head><body>{body}</body></html>',encoding='utf-8')
for n in ['expanded_variant_comparison.png','expanded_criterion_heatmap.png']:(EXP/n).write_bytes((ROOT/n).read_bytes())
print(EXP/'gutenberg_1000_fifth_pass_report.html')
