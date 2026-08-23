#!/usr/bin/env python3
"""Respectful, resumable Project Gutenberg corpus retrieval through rsync."""
import csv
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

SOURCE = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_corpus/gutenberg_100_candidates.csv')
ROOT = Path('/home/ubuntu/work_stage_intelligence/gutenberg_100_experiment')
TEXT_DIR = ROOT / 'source_texts'
LOG_PATH = ROOT / 'retrieval_log.json'
DELAY_SECONDS = 2.0
REMOTE = 'rsync.ibiblio.org::gutenberg-epub'


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def load_log():
    if LOG_PATH.exists():
        return json.loads(LOG_PATH.read_text(encoding='utf-8'))
    return {'policy': {
        'source': 'https://www.gutenberg.org/policy/robot_access.html',
        'method': 'Documented rsync generated-content mirror',
        'workers': 1,
        'minimum_delay_seconds': DELAY_SECONDS,
        'no_ip_rotation': True,
        'no_access_control_bypass': True,
        'cache_and_resume': True,
    }, 'records': []}


def save_log(log):
    LOG_PATH.write_text(json.dumps(log, indent=2), encoding='utf-8')


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    log = load_log()
    existing = {r['gutenberg_id']: r for r in log['records']}
    with SOURCE.open(encoding='utf-8') as source_file:
        rows = list(csv.DictReader(source_file))

    for index, row in enumerate(rows, 1):
        eid = row['gutenberg_id']
        target = TEXT_DIR / f'pg{eid}.txt'
        if target.exists() and target.stat().st_size > 1000:
            status = {'gutenberg_id': eid, 'title': row['title'], 'status': 'cached', 'bytes': target.stat().st_size, 'checked_at': utc_now()}
            existing[eid] = status
            print(f'[{index}/100] cached #{eid} {row["title"][:60]}')
            continue

        remote_path = f'{REMOTE}/{eid}/pg{eid}.txt'
        start = time.monotonic()
        cmd = ['rsync', '-a', '--partial', '--timeout=90', remote_path, str(target)]
        print(f'[{index}/100] retrieve #{eid} {row["title"][:60]}')
        result = subprocess.run(cmd, text=True, capture_output=True)
        if result.returncode == 0 and target.exists() and target.stat().st_size > 1000:
            status = {'gutenberg_id': eid, 'title': row['title'], 'status': 'retrieved', 'bytes': target.stat().st_size, 'checked_at': utc_now(), 'remote': remote_path}
        else:
            status = {'gutenberg_id': eid, 'title': row['title'], 'status': 'failed', 'checked_at': utc_now(), 'remote': remote_path, 'returncode': result.returncode, 'stderr': result.stderr[-800:]}
        existing[eid] = status
        log['records'] = [existing[k] for k in sorted(existing, key=lambda x: int(x))]
        save_log(log)
        elapsed = time.monotonic() - start
        wait = max(0.0, DELAY_SECONDS - elapsed)
        if wait:
            time.sleep(wait)

    retrieved = [r for r in existing.values() if r['status'] in {'retrieved', 'cached'}]
    failed = [r for r in existing.values() if r['status'] == 'failed']
    log['summary'] = {'total': len(rows), 'available_local': len(retrieved), 'failed': len(failed), 'completed_at': utc_now()}
    save_log(log)
    print(json.dumps(log['summary'], indent=2))


if __name__ == '__main__':
    main()
