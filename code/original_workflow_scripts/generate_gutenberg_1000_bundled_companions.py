#!/usr/bin/env python3
"""Generate missing Gutenberg reader companions in one structured call per work."""

from __future__ import annotations

import concurrent.futures as futures
import json
import os
import re
import time
from pathlib import Path

from openai import OpenAI

ROOT = Path("/home/ubuntu/work_stage_intelligence/gutenberg_1000_gauntlet")
CARDS = ROOT / "baseline" / "source_cards.json"
OUT = ROOT / "intermediates"
MODEL = "gpt-5-nano"
MAX_WORKERS = 10
VARIANTS = ("ai_communication", "plain_english", "ste")


def target(card: dict, variant: str) -> Path:
    return OUT / variant / f"pg{card['gutenberg_id']}.md"


def usable(path: Path, url: str) -> bool:
    if not path.exists() or path.stat().st_size < 700:
        return False
    content = path.read_text(encoding="utf-8", errors="replace")
    return url in content and "This guide does not replace the original text." in content


def prompt(card: dict, missing: list[str]) -> str:
    requirements = []
    if "ai_communication" in missing:
        requirements.append("ai_communication: 250–380 words. Headings: Purpose; What to Notice; Reading Route; Evidence and Limits; Essential Terms; Next Step. Use direct actor–claim language and state uncertainty when detail is not supported.")
    if "plain_english" in missing:
        requirements.append("plain_english: 250–380 words. Headings: Start Here; What the Work Is Doing; A Simple Map; Hard Parts; Essential Terms; Next Step. Use plain adult English, explicit transitions, and no patronizing tone.")
    if "ste" in missing:
        requirements.append("ste: 220–320 words. Headings: Scope; Before You Read; Read in This Order; Terms to Check; Source Limits; Next Step. Short active sentences only. Avoid: shall, utilize, ensure, verify, confirm, implement, facilitate, leverage, approximately, adequate, sufficient, obtain, procure, assist, identify, locate, inspect, require, perform, initiate, commence, terminate, proceed, maintain, retain, modify, calibrate, monitor, provide, notify, transport, optimize, maximize, minimize. Do not start a sentence with 'It is' or 'There are'. Do not present historical technical, medical, or scientific claims as current instruction.")
    return f"""Create non-destructive reader companions for a Project Gutenberg work. Return JSON only. Do not rewrite or replace the source, invent plot events, assert current truth for historical claims, or judge literary merit. Every non-null guide must contain the exact source URL and the exact sentence: 'This guide does not replace the original text.' Preserve ambiguity, historical distance, and the stated adaptation limit.

WORK: {card['title']} — {card['author']}
FAMILY: {card['family']}
SOURCE URL: {card['url']}
READER FRICTION: {card['friction_type']}
ADAPTATION LIMIT: {card['adaptation_limit']}
OPENING EXCERPT:\n{card['source_excerpt']}\n\nHIGH-FRICTION POINTER:\n{card['high_friction_excerpt']}\n
Create only these guide keys; use null for keys not requested:
{chr(10).join(requirements)}
"""


def one(card: dict) -> dict:
    eligible = bool(card["ste_eligible"])
    allowed = ["ai_communication", "plain_english"] + (["ste"] if eligible else [])
    missing = [variant for variant in allowed if not usable(target(card, variant), card["url"])]
    if not missing:
        return {"gutenberg_id": card["gutenberg_id"], "status": "cached", "written": []}
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"), base_url=os.environ.get("OPENAI_API_BASE"))
    schema = {
        "type": "object",
        "properties": {variant: {"type": ["string", "null"]} for variant in VARIANTS},
        "required": list(VARIANTS),
        "additionalProperties": False,
    }
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": "You create accurate, source-bound reader aids. Output strictly valid JSON."},
                    {"role": "user", "content": prompt(card, missing)},
                ],
                response_format={"type": "json_schema", "json_schema": {"name": "reader_companions", "strict": True, "schema": schema}},
                max_completion_tokens=2800,
            )
            obj = json.loads(response.choices[0].message.content)
            written = []
            for variant in missing:
                text = obj.get(variant)
                if not isinstance(text, str) or len(text.split()) < 170 or card["url"] not in text or "This guide does not replace the original text." not in text:
                    raise ValueError(f"invalid {variant}")
                out = target(card, variant); out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(text.strip() + "\n", encoding="utf-8")
                written.append(variant)
            return {"gutenberg_id": card["gutenberg_id"], "status": "generated", "written": written}
        except Exception as exc:
            if attempt == 2:
                return {"gutenberg_id": card["gutenberg_id"], "status": f"failed:{str(exc)[:160]}", "written": []}
            time.sleep(2 ** attempt)
    return {"gutenberg_id": card["gutenberg_id"], "status": "failed:unknown", "written": []}


def main() -> None:
    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    results = []
    with futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        for result in executor.map(one, cards):
            results.append(result)
            if len(results) % 25 == 0:
                (ROOT / "bundled_generation_progress.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
                print(json.dumps({"completed": len(results), "total": len(cards)}, indent=2), flush=True)
    summary = {"model": MODEL, "workers": MAX_WORKERS, "works": len(cards), "generated_work_records": sum(r["status"] == "generated" for r in results), "cached_work_records": sum(r["status"] == "cached" for r in results), "failed": [r for r in results if r["status"].startswith("failed")]}
    (ROOT / "bundled_generation_progress.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (ROOT / "bundled_generation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
