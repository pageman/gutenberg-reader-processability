#!/usr/bin/env python3
"""Generate resumable source-bound reader companions with the live Manus LLM proxy."""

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


def safe_name(value: str) -> str:
    return re.sub(r"[^a-z0-9_-]+", "_", value.lower())


def make_prompt(card: dict, kind: str) -> str:
    common = f"""You create a non-destructive reader companion for a Project Gutenberg work. You must not rewrite or replace the original text, invent plot events, assert current truth for historical claims, or judge literary merit. Base statements on the supplied metadata and excerpts only. Include the exact source URL and the exact sentence: 'This guide does not replace the original text.' Keep the guide 450–650 words in Markdown.

WORK: {card['title']} — {card['author']}
FAMILY: {card['family']}
SOURCE URL: {card['url']}
KNOWN READER FRICTION: {card['friction_type']}
ADAPTATION LIMIT: {card['adaptation_limit']}
SOURCE OPENING:\n{card['source_excerpt']}\n\nHIGH-FRICTION POINTER:\n{card['high_friction_excerpt']}\n"""
    if kind == "ai_communication":
        task = """Write sections titled Purpose, What to Notice, Reading Route, Evidence and Limits, Essential Terms, and Next Step. Use direct actor–claim language. Mark uncertainty where the excerpt cannot support a detail. Help the reader form a useful question before reading."""
    elif kind == "plain_english":
        task = """Write sections titled Start Here, What the Work Is Doing, A Simple Map, Hard Parts, Essential Terms, and Next Step. Use plain adult English, short paragraphs, defined terms, explicit links between ideas, and no patronizing tone. Preserve ambiguity and historical distance."""
    elif kind == "ste":
        task = """This work is technical/reference eligible. Write a bounded technical reading companion, not a rewrite. Use sections titled Scope, Before You Read, Read in This Order, Terms to Check, Source Limits, and Next Step. Use short active sentences. Avoid these prohibited terms: shall, utilize, ensure, verify, confirm, implement, facilitate, leverage, approximately, adequate, sufficient, obtain, procure, assist, identify, locate, inspect, require, perform, initiate, commence, terminate, proceed, maintain, retain, modify, calibrate, monitor, provide, notify, transport, optimize, maximize, minimize. Do not begin sentences with 'It is' or 'There are'. Keep descriptive sentences at 25 words or fewer. Do not present historical technical, medical, or scientific claims as current instruction."""
    else:
        raise ValueError(kind)
    return common + "\nTASK:\n" + task


def generate_one(item: tuple[dict, str]) -> tuple[str, str, str]:
    card, kind = item
    target = OUT / kind / f"pg{card['gutenberg_id']}.md"
    if target.exists() and target.stat().st_size > 600:
        return card["gutenberg_id"], kind, "cached"
    target.parent.mkdir(parents=True, exist_ok=True)
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"), base_url=os.environ.get("OPENAI_API_BASE"))
    prompt = make_prompt(card, kind)
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": "You write accurate, source-bound reading aids. Return Markdown only."},
                    {"role": "user", "content": prompt},
                ],
                max_completion_tokens=1300,
            )
            text = (response.choices[0].message.content or "").strip()
            if len(text.split()) < 250 or card["url"] not in text or "This guide does not replace the original text." not in text:
                raise ValueError("schema or preservation marker failed")
            target.write_text(text + "\n", encoding="utf-8")
            return card["gutenberg_id"], kind, "generated"
        except Exception as exc:
            if attempt == 2:
                return card["gutenberg_id"], kind, f"failed:{str(exc)[:180]}"
            time.sleep(2 ** attempt)
    return card["gutenberg_id"], kind, "failed:unknown"


def main() -> None:
    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    work = []
    for card in cards:
        for kind in ("ai_communication", "plain_english"):
            work.append((card, kind))
        if card["ste_eligible"]:
            work.append((card, "ste"))
    results = []
    with futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        for result in pool.map(generate_one, work):
            results.append({"gutenberg_id": result[0], "variant": result[1], "status": result[2]})
            if len(results) % 25 == 0:
                (ROOT / "companion_generation_progress.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
                print(json.dumps({"completed": len(results), "total": len(work)}, indent=2), flush=True)
    summary = {"model": MODEL, "workers": MAX_WORKERS, "total_requested": len(work), "generated": sum(item["status"] == "generated" for item in results), "cached": sum(item["status"] == "cached" for item in results), "failed": [item for item in results if item["status"].startswith("failed")]}
    (ROOT / "companion_generation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (ROOT / "companion_generation_progress.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
