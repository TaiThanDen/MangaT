#!/usr/bin/env python3
"""Restart the Boxes Gemma OCR worker after transient provider failures."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import time

ROOT = Path('/home/boxes/mangat-run/ocr-audit-20261123')
OUT = ROOT / 'reports/gemma-pending-scan-v1'
WORKER = ROOT / 'gemma_pending_scan.py'
PYTHON = Path('/home/boxes/mangat-run/venv/bin/python')
HARD_ERRORS = ('HTTP 401', 'HTTP 402', 'HTTP 403', 'key unavailable')


def current_status():
    try:
        return json.loads((OUT / 'status.json').read_text())
    except (OSError, ValueError):
        return {}


def recent_permanent_error():
    try:
        with sqlite3.connect(f"file:{OUT / 'progress.sqlite3'}?mode=ro", uri=True) as db:
            rows = db.execute("SELECT evidence FROM readings WHERE state='api_error' ORDER BY rowid DESC LIMIT 8")
            return any(any(code in (json.loads(row[0]).get('error') or '') for code in HARD_ERRORS)
                       for row in rows)
    except (sqlite3.Error, ValueError):
        return False



def latest_error_id():
    try:
        with sqlite3.connect(f"file:{OUT / 'progress.sqlite3'}?mode=ro", uri=True) as db:
            return db.execute("SELECT COALESCE(MAX(rowid), 0) FROM readings").fetchone()[0]
    except sqlite3.Error:
        return 0


def count_rate_limits(after_id):
    with sqlite3.connect(f"file:{OUT / 'progress.sqlite3'}?mode=ro", uri=True) as db:
        rows = db.execute("SELECT evidence FROM readings WHERE state='api_error' AND rowid > ?",
                          (after_id,))
        return sum('HTTP 429' in (json.loads(row[0]).get('error') or '') for row in rows)


def adjusted_workers(current, limit_events):
    return max(1, current - 3 * limit_events)

def worker_running():
    with (OUT / 'run.lock').open('a') as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        fcntl.flock(handle, fcntl.LOCK_UN)
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=8)
    parser.add_argument('--max-calls', type=int, default=243563)
    parser.add_argument('--check-interval', type=int, default=15)
    args = parser.parse_args()
    if not 1 <= args.workers <= 40 or args.max_calls < 1 or args.check_interval < 1:
        parser.error('invalid worker count, call limit, or check interval')
    OUT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (OUT / 'supervisor.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        supervise(args)


def supervise(args):
    delay = 30
    last_count = None
    settings = OUT / 'adaptive-workers.json'
    try:
        worker_count = min(args.workers, max(1, int(json.loads(settings.read_text())['workers'])))
    except (OSError, ValueError, KeyError, TypeError):
        worker_count = args.workers
    cursor = latest_error_id()
    while True:
        if worker_running():
            time.sleep(args.check_interval)
            continue
        state = current_status()
        try:
            hits = count_rate_limits(cursor)
            cursor = latest_error_id()
        except (sqlite3.Error, ValueError):
            hits = 0
        if hits:
            worker_count = adjusted_workers(worker_count, hits)
            temporary = settings.with_suffix('.tmp')
            temporary.write_text(json.dumps({'workers': worker_count}) + '\n')
            temporary.replace(settings)
            print(f"API limit observed {hits} time(s), next worker count {worker_count}", flush=True)
        status = state.get('status')
        count = state.get('checkpoint_rows', 0)
        if status == 'queue_exhausted':
            print('Queue completed', flush=True)
            return
        if status == 'provider_pause' and recent_permanent_error():
            print('Stopped: authentication, authorization or billing error needs attention', flush=True)
            return
        if last_count is None or count > last_count:
            delay = 30
        else:
            delay = min(delay * 2, 900)
        last_count = count
        print(f"Worker stopped with status {status}; retry in {delay}s, checkpoint {count}", flush=True)
        time.sleep(delay)
        if worker_running():
            continue
        with (OUT / 'worker.log').open('a') as log:
            result = subprocess.run([str(PYTHON), '-u', str(WORKER), '--workers', str(worker_count),
                                     '--max-calls', str(args.max_calls)],
                                    cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
        print(f'Worker exited with code {result.returncode}', flush=True)


if __name__ == '__main__':
    main()
