#!/usr/bin/env python3
import json
from openai import OpenAI

cards = json.load(open('/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet/baseline/source_cards.json', encoding='utf-8'))
card = cards[0]
client = OpenAI()
prompt = f"Return JSON only with keys ai_communication and plain_english. Each value must be a 180 word source-linked reading guide for {card['title']} by {card['author']}. Include {card['url']} and the exact sentence: This guide does not replace the original text. Source excerpt: {card['source_excerpt'][:2500]}"
r = client.chat.completions.create(model='gpt-5-mini', messages=[{'role':'user','content':prompt}], max_completion_tokens=1400)
print(json.dumps({'finish_reason': r.choices[0].finish_reason if r.choices else None, 'content': r.choices[0].message.content if r.choices else None}, ensure_ascii=False, indent=2))
