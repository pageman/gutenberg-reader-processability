#!/usr/bin/env python3
from pathlib import Path
import markdown

ROOT=Path('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet/analysis')
EXPORT=ROOT/'export'; EXPORT.mkdir(exist_ok=True)
source=(ROOT/'gutenberg_1000_readability_gauntlet.md').read_text(encoding='utf-8')
html=markdown.markdown(source,extensions=['tables','fenced_code'])
css='''<style>@page{size:A4;margin:18mm}body{font-family:Georgia,serif;color:#1d2630;line-height:1.46;max-width:900px;margin:30px auto;padding:0 28px}h1,h2{font-family:Arial,sans-serif;color:#17324d}h1{font-size:32px;border-bottom:4px solid #cf7b3c;padding-bottom:12px}h2{margin-top:30px;font-size:22px}table{border-collapse:collapse;width:100%;font-size:12px;margin:18px 0}th{background:#17324d;color:white}td,th{padding:8px;border:1px solid #cbd5e1;text-align:left}tr:nth-child(even){background:#f4f7f9}img{max-width:100%;border:1px solid #cbd5e1;margin:12px 0}blockquote{border-left:4px solid #cf7b3c;padding-left:14px;color:#415363}code{background:#f1f5f9;padding:2px 4px}</style>'''
(EXPORT/'gutenberg_1000_readability_gauntlet.html').write_text(f'<!doctype html><html><head><meta charset="utf-8">{css}</head><body>{html}</body></html>',encoding='utf-8')
print(EXPORT/'gutenberg_1000_readability_gauntlet.html')
