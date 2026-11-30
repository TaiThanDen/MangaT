#!/usr/bin/env python3
"""Resumable private research collector. This is not MangaT's app connector.

Discover Vietnamese-edition candidates, verify readable chapter metadata, choose
continuous group-specific JA/VI or EN/VI ranges, then download with bounded workers.
Raw responses, SQLite state, pages and logs must remain outside this repository.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import contextlib
import datetime as dt
import decimal
import fcntl
import hashlib
import ipaddress
import json
import logging
import os
from pathlib import Path
import re
import signal
import socket
import sqlite3
import ssl
import threading
import time
from urllib.parse import urlencode, urlparse
import uuid
import warnings
import email.utils

import httpx
from PIL import Image

API = 'https://api.mangadex.org'
USER_AGENT = 'MangaT-Research/0.5 (private contextual translation research)'
LANGUAGES = ('ja', 'vi', 'en')
TEST_WORK_ID = 'f9c33607-9180-4ba6-b85c-e4b5faee7192'
API_RPS_CEILING = 4
API_RPS_START = 2
GIB = 1024 ** 3
LOG = logging.getLogger('mangat.collect')


def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def hash_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(path)


def chapter_number(value):
    if value is None or not str(value).strip():
        return None
    try:
        number = decimal.Decimal(str(value).strip())
        return number if number.is_finite() else None
    except decimal.InvalidOperation:
        return None


def number_label(value):
    number = chapter_number(value)
    return format(number.normalize(), 'f') if number is not None else None


def continuous_ranges(numbers):
    """Decimals are retained later but never used to manufacture integer continuity."""
    integers = sorted({int(n) for n in numbers if n is not None and n == int(n)})
    runs = []
    for number in integers:
        if runs and number == runs[-1][-1] + 1:
            runs[-1].append(number)
        else:
            runs.append([number])
    return runs


def group_key(chapter):
    groups = tuple(sorted(r['id'] for r in chapter.get('relationships', [])
                          if r['type'] == 'scanlation_group'))
    if groups:
        return groups
    uploaders = tuple(sorted('uncredited-uploader:' + r['id']
                             for r in chapter.get('relationships', []) if r['type'] == 'user'))
    return uploaders or ('uncredited-release:' + chapter['id'],)


def chapter_usable(chapter):
    a = chapter['attributes']
    return (a.get('pages', 0) > 0 and not a.get('externalUrl')
            and not a.get('isUnavailable') and a.get('translatedLanguage') in LANGUAGES)


def select_work(resource, chapters, *, japanese_audit=False):
    """Presence and continuity come from chapters, never availableTranslatedLanguages.

    Keep one stable provider-group bucket per language. Stop a numbered run at its first
    integer hole: 1..45,65..70 yields 1..45, not a fabricated continuous 70 chapters.
    Labels select acquisition candidates; no page/semantic alignment is inferred.
    """
    if resource['id'] == TEST_WORK_ID:
        return {'eligible': False, 'reason': 'provider_test_fixture_not_story'}
    buckets = {language: collections.defaultdict(list) for language in LANGUAGES}
    for chapter in chapters:
        if chapter_usable(chapter):
            buckets[chapter['attributes']['translatedLanguage']][group_key(chapter)].append(chapter)
    for language in LANGUAGES:
        for group, entries in list(buckets[language].items()):
            volumes = collections.defaultdict(set)
            for entry in entries:
                a = entry['attributes']; label = number_label(a.get('chapter'))
                if label is not None and a.get('volume') is not None:
                    volumes[label].add(str(a['volume']).strip())
            if any(len(values) > 1 for values in volumes.values()):
                # Chapter 1 repeated across known volumes needs volume-aware review.
                # Never silently collapse those releases into one numbered sequence.
                del buckets[language][group]
    if not buckets['vi']:
        return {'eligible': False, 'reason': 'no_available_Vietnamese_chapter'}
    choices = []
    pairs = (('ja', 'vi'),) if japanese_audit else (('ja', 'vi'), ('en', 'vi'))
    for tier, pair in enumerate(pairs):
        for ga, ca in buckets[pair[0]].items():
            for gb, cb in buckets[pair[1]].items():
                na = {chapter_number(c['attributes'].get('chapter')) for c in ca} - {None}
                nb = {chapter_number(c['attributes'].get('chapter')) for c in cb} - {None}
                common = na & nb
                runs = continuous_ranges(common)
                opening = [run for run in runs if run[0] in (0, 1)]
                eligible_runs = runs if japanese_audit else opening
                if eligible_runs:
                    run = max(eligible_runs, key=len)
                    chosen = {n for n in common if decimal.Decimal(run[0]) <= n <= decimal.Decimal(run[-1])}
                    key = (tier, -len(run), run[0] not in (0, 1), -len(chosen))
                    choices.append((key, pair, ga, gb, chosen, run, ca, cb))
                elif common and not runs:
                    # A single decimal/special numbered chapter is a valid sample,
                    # but is never advertised as a multi-chapter continuous run.
                    chosen = {min(common)}
                    choices.append(((tier, 0, True, -1), pair, ga, gb, chosen, [], ca, cb))
                elif len(ca) == len(cb) == 1 and not na and not nb:
                    choices.append(((tier, 0, True, -1), pair, ga, gb, {None}, [], ca, cb))
        if choices:
            break
    if not choices:
        reason = ('no_shared_available_JA_VI_chapter_labels' if japanese_audit
                  else 'no_shared_available_JA_VI_or_EN_VI_chapter_labels')
        return {'eligible': False, 'reason': reason}
    _, pair, ga, gb, selected, run, ca, cb = min(choices, key=lambda x: x[0])
    selected_buckets = {pair[0]: (ga, ca), pair[1]: (gb, cb)}
    third = 'en' if pair[0] == 'ja' else 'ja'
    compatible = []
    for group, entries in (() if japanese_audit else buckets[third].items()):
        matching = [c for c in entries if chapter_number(c['attributes'].get('chapter')) in selected]
        third_numbers = {chapter_number(c['attributes'].get('chapter')) for c in matching} - {None}
        third_runs = [r for r in continuous_ranges(third_numbers) if r[0] in (0, 1)]
        if third_runs:
            third_run = max(third_runs, key=len)
            matching = [c for c in matching if chapter_number(c['attributes'].get('chapter')) is not None
                        and third_run[0] <= chapter_number(c['attributes'].get('chapter')) <= third_run[-1]]
        elif third_numbers:
            matching = [c for c in matching if len(selected) == 1
                        and chapter_number(c['attributes'].get('chapter')) in selected
                        and not continuous_ranges(third_numbers)]
        elif selected == {None}:
            matching = matching if len(entries) == 1 else []
        else:
            matching = []
        if matching:
            compatible.append((len(matching), group, matching))
    if compatible:
        _, group, entries = max(compatible, key=lambda x: x[0])
        selected_buckets[third] = (group, entries)
    releases = []
    for language, (group, entries) in selected_buckets.items():
        by_label = collections.defaultdict(list)
        for c in entries:
            if chapter_number(c['attributes'].get('chapter')) in selected:
                by_label[number_label(c['attributes'].get('chapter'))].append(c)
        for label, alternatives in by_label.items():
            release = max(alternatives, key=lambda c: (c['attributes'].get('version', 0),
                                                       c['attributes'].get('updatedAt', ''), c['id']))
            releases.append(release)
    releases.sort(key=lambda c: (chapter_number(c['attributes'].get('chapter')) or decimal.Decimal(0),
                                LANGUAGES.index(c['attributes']['translatedLanguage']), c['id']))
    def gaps_in(values):
        integers = sorted(int(n) for n in values if n is not None and n == int(n))
        return [[a + 1, b - 1] for a, b in zip(integers, integers[1:]) if b > a + 1]
    gaps_by_language = {language: gaps_in({chapter_number(c['attributes'].get('chapter')) for c in entries})
                        for language, (_, entries) in selected_buckets.items()}
    primary_common = ({chapter_number(c['attributes'].get('chapter')) for c in ca}
                      & {chapter_number(c['attributes'].get('chapter')) for c in cb}) - {None}
    return {'eligible': True, 'pair': list(pair), 'tier': 0 if pair[0] == 'ja' else 1,
            'selected_groups': {language: list(group) for language, (group, _) in selected_buckets.items()},
            'selected_labels': [None if n is None else format(n.normalize(), 'f')
                                for n in sorted(selected, key=lambda n: (n is None, n or decimal.Decimal(0)))],
            'integer_run': {'start': run[0] if run else None, 'end': run[-1] if run else None, 'length': len(run)},
            'starts_at_opening_label': bool(run and run[0] in (0, 1)),
            'detected_integer_gaps': gaps_in(primary_common), 'gaps_by_selected_language': gaps_by_language,
            'chapter_resources': releases, 'alignment': 'label_candidates_only_not_content_aligned',
            'unnumbered_match': None in selected, 'human_approved': False}


class Halt(Exception):
    pass


class LimitReached(Halt):
    pass


class RateGate:
    def __init__(self, seconds):
        self.seconds, self.last, self.lock = seconds, 0.0, threading.Lock()
        self.not_before = 0.0

    def wait(self, stop):
        while True:
            with self.lock:
                delay = max(self.last + self.seconds, self.not_before) - time.monotonic()
                if delay <= 0:
                    self.last = time.monotonic()
                    return
            if stop.wait(delay): raise Halt('Stopped')

    def cooldown(self, seconds):
        with self.lock:
            self.not_before = max(self.not_before, time.monotonic() + seconds)


class AdaptiveImageGate(RateGate):
    """Bounded image pace, reduced after transport/server errors; API limits are separate."""
    def __init__(self, ceiling_rps, start_rps=None, minimum_rps=1, hold_after_error=False, learned_rps=None):
        super().__init__(1 / min(ceiling_rps, start_rps or ceiling_rps))
        self.minimum_interval = 1 / ceiling_rps
        self.maximum_interval = 1 / minimum_rps
        self.successes = 0
        self.hold_after_error = hold_after_error
        self.learned_rps = min(ceiling_rps, max(minimum_rps, learned_rps)) if learned_rps is not None else None
        if self.learned_rps is not None:
            self.seconds = 1 / self.learned_rps

    def feedback(self, success):
        with self.lock:
            if not success:
                self.seconds = min(self.maximum_interval, self.seconds * 2)
                self.successes = 0
                if self.hold_after_error:
                    self.learned_rps = 1 / self.seconds
            elif self.learned_rps is None:
                self.successes += 1
                if self.successes >= 30:
                    self.seconds = max(self.minimum_interval, self.seconds / 1.1)
                    self.successes = 0

    @property
    def current_rps(self):
        with self.lock:
            return 1 / self.seconds


class StableImageGate(RateGate):
    """Probe slowly, retaining a safety margin below observed HTTP 429 rates."""
    def __init__(self, ceiling_rps, start_rps=5, learned_ceiling=None, failed_rps=None):
        self.ceiling_rps = ceiling_rps
        self.learned_ceiling = learned_ceiling
        self.failed_rps = failed_rps
        effective = min(ceiling_rps, learned_ceiling or ceiling_rps)
        super().__init__(1 / min(effective, max(1, start_rps)))
        self.stable_since = time.monotonic()
        self.last_reduction = float('-inf')
        self.successes = 0

    def cooldown(self, seconds):
        super().cooldown(seconds)
        with self.lock:
            self.stable_since = max(self.stable_since, self.not_before)
            self.successes = 0

    def feedback(self, success, status=None):
        with self.lock:
            now = time.monotonic()
            if not success:
                self.stable_since = max(now, self.not_before)
                self.successes = 0
                # In-flight failures from one burst must not halve the pace per worker.
                if now - self.last_reduction < 20:
                    return
                current = 1 / self.seconds
                if status == 429:
                    self.failed_rps = min(self.failed_rps or current, current)
                    safe = max(1, current * .8)
                    self.learned_ceiling = min(self.learned_ceiling or safe, safe)
                self.seconds = 1 / max(1, current / 2)
                self.last_reduction = now
            else:
                self.successes += 1
                if now - self.stable_since >= 180 and self.successes >= 30:
                    ceiling = min(self.ceiling_rps, self.learned_ceiling or self.ceiling_rps)
                    self.seconds = 1 / min(ceiling, (1 / self.seconds) * 1.1)
                    self.stable_since = now
                    self.successes = 0

    @property
    def current_rps(self):
        with self.lock:
            return 1 / self.seconds

    def snapshot(self):
        with self.lock:
            return {'version': 1, 'current_rps': 1 / self.seconds,
                    'learned_ceiling': self.learned_ceiling, 'failed_rps': self.failed_rps,
                    'stable_window_seconds': 180, 'increase_factor': 1.1}


class StorageBudget:
    def __init__(self, root, max_bytes, reserve_bytes):
        self.root, self.max_bytes, self.reserve_bytes = root, max_bytes, reserve_bytes
        self.received, self.lock = 0, threading.Lock()

    def consume(self, size):
        with self.lock:
            if self.received + size > self.max_bytes:
                raise LimitReached('Configured transfer budget reached')
            free = os.statvfs(self.root).f_bavail * os.statvfs(self.root).f_frsize
            if free - size < self.reserve_bytes:
                raise LimitReached('Storage reserve reached')
            self.received += size


class State:
    def __init__(self, path):
        self.path, self.local = path, threading.local()
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS works(id TEXT PRIMARY KEY, record TEXT NOT NULL, checked_at TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, work_id TEXT NOT NULL, resource TEXT NOT NULL,
            state TEXT NOT NULL DEFAULT 'pending', wave INTEGER NOT NULL, tier INTEGER NOT NULL,
            ordinal INTEGER NOT NULL, error TEXT, updated_at TEXT NOT NULL);
          CREATE INDEX IF NOT EXISTS jobs_queue ON jobs(state,wave,tier,ordinal);
          CREATE TABLE IF NOT EXISTS pages(chapter_id TEXT NOT NULL, page_index INTEGER NOT NULL,
            record TEXT NOT NULL, PRIMARY KEY(chapter_id,page_index));
        ''')

    @property
    def db(self):
        if not hasattr(self.local, 'connection'):
            connection = sqlite3.connect(self.path, timeout=60, isolation_level=None)
            connection.row_factory = sqlite3.Row
            connection.execute('PRAGMA journal_mode=WAL')
            connection.execute('PRAGMA synchronous=FULL')
            self.local.connection = connection
        return self.local.connection

    def claim(self, chapter_plan=None):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            scope = " AND id IN (SELECT value FROM json_each(?))" if chapter_plan is not None else ""
            params = (chapter_plan,) if chapter_plan is not None else ()
            row = self.db.execute("SELECT * FROM jobs WHERE state='pending'" + scope
                                  + " ORDER BY wave,tier,ordinal,id LIMIT 1", params).fetchone()
            if row:
                self.db.execute("UPDATE jobs SET state='active',updated_at=? WHERE id=?", (utc_now(), row['id']))
            self.db.execute('COMMIT')
            return dict(row) if row else None
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def finish(self, chapter_id, state, error=None):
        self.db.execute('UPDATE jobs SET state=?,error=?,updated_at=? WHERE id=?',
                        (state, error, utc_now(), chapter_id))

    def save_page(self, chapter_id, record):
        self.db.execute('INSERT OR REPLACE INTO pages VALUES(?,?,?)',
                        (chapter_id, record['page_index_1based'], json.dumps(record, ensure_ascii=False)))

    def chapter_pages(self, chapter_id):
        return [json.loads(row[0]) for row in self.db.execute(
            'SELECT record FROM pages WHERE chapter_id=? ORDER BY page_index', (chapter_id,))]


class Collector:
    def __init__(self, args):
        self.args, self.root = args, Path(args.output).resolve()
        if any((parent / '.git').exists() for parent in (self.root, *self.root.parents)):
            raise ValueError('Downloaded data must be outside the Git repository')
        parts = self.root.parts
        if parts[:3] == ('/', 'run', 'media'):
            mount = Path(*parts[:5])
            if not mount.is_mount():
                raise ValueError(f'Required data volume is not mounted: {mount}')
        self.root.mkdir(parents=True, exist_ok=True)
        self.auto = self.root / 'automation'
        self.auto.mkdir(exist_ok=True)
        self.lock = (self.auto / 'collector.lock').open('a+')
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.lock.seek(0); self.lock.truncate(); self.lock.write(str(os.getpid())); self.lock.flush()
        self.stop, self.discovery_done = threading.Event(), threading.Event()
        self.discovery_complete = False
        self.candidate_metadata_count, self.candidate_metadata_total = 0, None
        self.api_ceiling = 1 if (args.audit_ja_vi or args.chapter_plan) else API_RPS_CEILING
        self.api_gate = AdaptiveImageGate(self.api_ceiling,
            start_rps=min(API_RPS_START, self.api_ceiling), minimum_rps=.25)
        previous_status = self.auto / 'status.json'
        previous = json.loads(previous_status.read_text()) if previous_status.exists() else {}
        policy = previous.get('image_pace_policy', {})
        self.image_gate = StableImageGate(args.image_rps,
            start_rps=policy.get('current_rps', previous.get('image_rps_current', 5)),
            learned_ceiling=policy.get('learned_ceiling'), failed_rps=policy.get('failed_rps'))
        self.home_gate = RateGate(2.1)
        self.budget = StorageBudget(self.root, int(args.max_download_gib * GIB), int(args.reserve_gib * GIB))
        tls = ssl.create_default_context(); tls.minimum_version = ssl.TLSVersion.TLSv1_3
        self.client = httpx.Client(verify=tls, headers={'User-Agent': USER_AGENT},
            timeout=httpx.Timeout(60, connect=20), limits=httpx.Limits(max_connections=args.workers + 2,
            max_keepalive_connections=args.workers + 2), follow_redirects=False)
        self.state = State(self.auto / 'state.sqlite3')
        self.events_lock, self.assets_lock, self.report_lock = threading.Lock(), threading.Lock(), threading.Lock()
        self.halt_lock = threading.Lock()
        self.report_failures, self.network_failures = 0, 0
        self.halt_reason, self.started_at = None, utc_now()
        self.last_catalog_export = 0.0
        self.audit_dir = self.auto / 'ja-vi-audit'
        self.chapter_plan = None
        self.legacy_pages = {}
        self.import_legacy()

    def event(self, kind, **fields):
        value = {'at': utc_now(), 'kind': kind, **fields}
        with self.events_lock:
            with (self.auto / 'events.jsonl').open('a') as stream:
                stream.write(json.dumps(value, ensure_ascii=False) + '\n')

    def halt(self, reason):
        with self.halt_lock:
            if self.halt_reason is None:
                self.halt_reason = reason
        self.stop.set()

    def import_legacy(self):
        for path in (self.root / 'normalized/acquisitions').glob('*.json'):
            try:
                record = json.loads(path.read_text())
                for page in record.get('pages', []):
                    self.legacy_pages[(record['chapter_id'], page['source_filename'])] = page
            except (OSError, ValueError, KeyError):
                LOG.warning('Cannot import legacy manifest %s', path.name)

    def source_cooldown(self, headers):
        delay = 20.0
        try:
            if headers.get('retry-after'):
                value = headers['retry-after']
                try: delay = float(value)
                except ValueError:
                    delay = email.utils.parsedate_to_datetime(value).timestamp() - time.time()
            elif headers.get('x-ratelimit-retry-after'):
                delay = float(headers['x-ratelimit-retry-after']) - time.time()
        except (ValueError, TypeError, OverflowError):
            delay = 20.0
        delay = max(1, delay)
        if delay > 3600:
            self.halt('HTTP 429 requests cooldown longer than one hour; checkpoint saved')
            raise Halt(self.halt_reason)
        self.api_gate.cooldown(delay)
        self.image_gate.cooldown(delay)
        self.event('source_cooldown', seconds=delay, headers={k: headers[k] for k in
                   ('retry-after', 'x-ratelimit-retry-after') if k in headers})

    def json_get(self, path, params=(), ttl=3600):
        url = API + path + ('?' + urlencode(params) if params else '')
        key = hashlib.sha256(url.encode()).hexdigest()
        raw = self.root / 'raw/api' / (key + '.json')
        receipt = raw.with_name(key + '.receipt.json')
        if ttl and raw.exists() and receipt.exists():
            old = json.loads(receipt.read_text())
            age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(old['recorded_at'])).total_seconds()
            if age < ttl and old['sha256'] == hash_file(raw):
                immutable = self.root / 'raw/api/by-content' / (old['sha256'] + '.json')
                if not immutable.exists():
                    immutable.parent.mkdir(parents=True, exist_ok=True)
                    immutable.write_bytes(raw.read_bytes())
                return json.loads(raw.read_text()), {**old, 'path': immutable.relative_to(self.root).as_posix()}
        for attempt in range(3):
            if path.startswith('/at-home/'):
                self.home_gate.wait(self.stop)
            self.api_gate.wait(self.stop)
            try:
                response = self.client.get(url)
                headers = {k: v for k, v in response.headers.items() if k in (
                    'etag', 'last-modified', 'x-request-id', 'retry-after',
                    'x-ratelimit-retry-after', 'x-ratelimit-remaining')}
                self.event('api', url=url, status=response.status_code, headers=headers)
                if response.is_error:
                    self.event('api_error_response', url=url, status=response.status_code,
                               body_excerpt=response.text[:4096], attempt=attempt + 1)
                if response.status_code == 403:
                    self.halt(f'API HTTP {response.status_code}; retry guidance: {headers}')
                    raise Halt(self.halt_reason)
                if response.status_code == 429:
                    self.api_gate.feedback(False)
                    self.source_cooldown(response.headers)
                    if attempt < 2: continue
                    self.halt('API HTTP 429 after bounded cooldown retries; checkpoint saved')
                    raise Halt(self.halt_reason)
                # A live metadata page returned 400 once and 200 on the identical
                # request later. Bound this retry too; never retry 403/429 here.
                if (response.status_code == 400 or response.status_code >= 500) and attempt < 2:
                    self.api_gate.feedback(False)
                    if self.stop.wait(2 ** (attempt + 1)): raise Halt('Stopped')
                    continue
                response.raise_for_status()
                data = response.json()
                if data.get('result') != 'ok':
                    raise ValueError('API did not return result=ok')
                if len(response.content) > 32 * 1024 * 1024:
                    raise ValueError('Metadata response exceeds cap')
                raw.parent.mkdir(parents=True, exist_ok=True)
                temp = raw.with_suffix('.' + uuid.uuid4().hex + '.part')
                digest = hashlib.sha256(response.content).hexdigest()
                immutable = self.root / 'raw/api/by-content' / (digest + '.json')
                if not immutable.exists():
                    immutable.parent.mkdir(parents=True, exist_ok=True)
                    immutable_temp = immutable.with_suffix('.' + uuid.uuid4().hex + '.tmp')
                    immutable_temp.write_bytes(response.content); immutable_temp.replace(immutable)
                temp.write_bytes(response.content); temp.replace(raw)
                saved = {'url': url, 'recorded_at': utc_now(), 'http_status': 200,
                         'path': immutable.relative_to(self.root).as_posix(), 'bytes': raw.stat().st_size,
                         'sha256': digest, 'headers': headers}
                atomic_json(receipt, saved)
                self.network_failures = 0
                self.api_gate.feedback(True)
                return data, saved
            except httpx.TransportError as error:
                self.api_gate.feedback(False)
                self.event('api_transport_error', url=url, error=type(error).__name__, attempt=attempt + 1)
                if attempt == 2:
                    self.halt('API connection failed after bounded retries: ' + type(error).__name__)
                    raise Halt(self.halt_reason) from error
                if self.stop.wait(2 ** (attempt + 1)): raise Halt('Stopped')
        raise Halt('API retries exhausted')

    @staticmethod
    def readable_params():
        return [('includeEmptyPages', 0), ('includeExternalUrl', 0), ('includeUnavailable', '0'),
                ('includeFutureUpdates', 0), ('includeFuturePublishAt', 0)]

    def discovery(self):
        try:
            candidates, receipts, metadata_receipts = {}, [], {}
            audit = self.args.audit_ja_vi
            for offset in range(0, 10000, 100):
                params = [('limit', 100), ('offset', offset), ('availableTranslatedLanguage[]', 'ja' if audit else 'vi'),
                          ('hasAvailableChapters', 'true'), ('order[createdAt]', 'asc'),
                          ('includes[]', 'author'), ('includes[]', 'artist')]
                params += [('contentRating[]', rating) for rating in self.args.ratings]
                data, receipt = self.json_get('/manga', params, ttl=86400 if audit else 3600)
                receipts.append(receipt)
                for resource in data['data']:
                    candidates[resource['id']] = resource
                    metadata_receipts[resource['id']] = receipt
                self.candidate_metadata_count = len(candidates)
                self.candidate_metadata_total = data.get('total')
                atomic_json((self.audit_dir if audit else self.auto) / 'candidate-pool.json', {'recorded_at': utc_now(),
                    'api_total': data.get('total'), 'records': list(candidates.values()),
                    'receipts': receipts, 'original_language_filter': None, 'ratings': self.args.ratings,
                    'pagination_complete': offset + len(data['data']) >= data.get('total', 0)})
                LOG.info('Candidate metadata %d/%s', len(candidates), data.get('total'))
                if offset + len(data['data']) >= data.get('total', 0): break
            else:
                raise Halt('Discovery exceeds documented pagination window; subdivision is required')
            ordered = sorted(candidates.values(), key=lambda r: (
                'ja' not in r['attributes'].get('availableTranslatedLanguages', []),
                'en' not in r['attributes'].get('availableTranslatedLanguages', []), r['id']))
            for index, resource in enumerate(ordered):
                if self.stop.is_set(): break
                audit_record = self.audit_dir / 'works' / (str(uuid.UUID(resource['id'])) + '.json') if audit else None
                if audit_record is not None:
                    saved = json.loads(audit_record.read_text()) if audit_record.exists() else {}
                    checked = (saved['checked_at'],) if saved.get('audit_ratings') == self.args.ratings else None
                else:
                    checked = self.state.db.execute('SELECT checked_at FROM works WHERE id=?', (resource['id'],)).fetchone()
                if checked:
                    age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(checked[0])).total_seconds()
                    if age < 86400: continue
                try:
                    self.screen(resource, index, metadata_receipts[resource['id']])
                except httpx.HTTPStatusError as error:
                    if error.response.status_code not in (404, 410): raise
                    record = {'source_work_id': resource['id'], 'title': resource['attributes']['title'],
                        'original_language': resource['attributes'].get('originalLanguage'),
                        'selection': {'eligible': False, 'reason': 'work_withdrawn_or_feed_unavailable'},
                        'checked_at': utc_now(), 'metadata_evidence': metadata_receipts[resource['id']],
                        'human_approved': False}
                    if audit_record is not None:
                        atomic_json(audit_record, {**record, 'audit_ratings': self.args.ratings})
                    else:
                        self.state.db.execute('INSERT OR REPLACE INTO works VALUES(?,?,?)',
                            (resource['id'], json.dumps(record, ensure_ascii=False), record['checked_at']))
                if index % 25 == 0:
                    LOG.info('Screened candidates %d/%d', index + 1, len(ordered))
                    self.write_status()
            else:
                self.discovery_complete = True
        except (Halt, Exception) as error:
            self.event('discovery_stopped', error=type(error).__name__, detail=str(error))
            self.halt(str(error))
        finally:
            self.discovery_done.set()

    def screen(self, resource, index, metadata_receipt):
        mid = resource['id']
        self.budget.consume(0)
        params = [('limit', 1), ('translatedLanguage[]', 'vi')] + self.readable_params()
        params += [('contentRating[]', rating) for rating in self.args.ratings]
        audit = self.args.audit_ja_vi
        ttl = 86400 if audit else 3600
        probe, evidence = self.json_get(f'/manga/{mid}/feed', params, ttl=ttl)
        chapters, receipts = [], [evidence]
        complete = True
        if probe['data']:
            for offset in range(0, 10000, 500):
                params = [('limit', 500), ('offset', offset), ('includes[]', 'scanlation_group'),
                          ('order[chapter]', 'asc')] + self.readable_params()
                params += [('translatedLanguage[]', language) for language in (('ja', 'vi') if audit else LANGUAGES)]
                params += [('contentRating[]', rating) for rating in self.args.ratings]
                data, receipt = self.json_get(f'/manga/{mid}/feed', params, ttl=ttl)
                receipts.append(receipt); chapters.extend(data['data'])
                if offset + len(data['data']) >= data.get('total', 0): break
            else: complete = False
        selection = select_work(resource, chapters, japanese_audit=audit)
        if not complete:
            selection = {'eligible': False, 'reason': 'feed_pagination_incomplete_not_safe_to_claim_continuity'}
        attributes = resource['attributes']
        availability = {}
        for language in LANGUAGES:
            entries = [c for c in chapters if chapter_usable(c) and c['attributes']['translatedLanguage'] == language]
            availability[language] = {'release_count': len(entries),
                'numbered_label_count': len({number_label(c['attributes'].get('chapter')) for c in entries} - {None}),
                'group_count': len({group_key(c) for c in entries})}
        record = {'work_id': 'mangadex:' + mid, 'source_work_id': mid, 'title': attributes['title'],
            'original_language': attributes.get('originalLanguage'),
            'original_language_evidence': {'kind': 'MangaDex_metadata_assertion_not_supplied_edition_language',
                                          'receipt': metadata_receipt},
            'aliases': attributes.get('altTitles', []),
            'tags': [t['attributes']['name'].get('en') for t in attributes.get('tags', [])],
            'metadata_revision': attributes.get('version'), 'metadata_updated_at': attributes.get('updatedAt'),
            'metadata_declared_languages': attributes.get('availableTranslatedLanguages', []),
            'authors': [{'id': r['id'], 'role': r['type'], 'name': r.get('attributes', {}).get('name')}
                        for r in resource.get('relationships', []) if r['type'] in ('author', 'artist')],
            'available_chapters': availability, 'selection': selection,
            'chapter_feed_pagination_complete': complete, 'evidence': receipts,
            'rights': 'local private research only; no redistribution eligibility inferred',
            'human_approved': False, 'checked_at': utc_now()}
        if audit:
            atomic_json(self.audit_dir / 'works' / (str(uuid.UUID(mid)) + '.json'),
                        {**record, 'audit_ratings': self.args.ratings})
            return
        # Full source release resources stay local. Public display never includes group contact details.
        self.state.db.execute('INSERT OR REPLACE INTO works VALUES(?,?,?)',
                              (mid, json.dumps(record, ensure_ascii=False), record['checked_at']))
        if selection['eligible']:
            selected = selection['chapter_resources']
            first = selection['selected_labels'][0]
            for order, chapter in enumerate(selected):
                wave = int(number_label(chapter['attributes'].get('chapter')) != first)
                self.state.db.execute('''INSERT INTO jobs(id,work_id,resource,wave,tier,ordinal,updated_at)
                    VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET resource=excluded.resource,
                    wave=excluded.wave,tier=excluded.tier,ordinal=excluded.ordinal,
                    state=CASE WHEN jobs.resource != excluded.resource THEN 'pending' ELSE jobs.state END''',
                    (chapter['id'], mid, json.dumps(chapter, ensure_ascii=False), wave,
                     selection['tier'], index * 10000 + order, utc_now()))
        LOG.info('Work %s eligible=%s pair=%s run=%s', next(iter(attributes['title'].values())),
                 selection['eligible'], selection.get('pair'), selection.get('integer_run'))

    def validate_delivery(self, base):
        parsed = urlparse(base)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError('Invalid provider image destination')
        for answer in socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM):
            if not ipaddress.ip_address(answer[4][0]).is_global:
                raise ValueError('Private/local provider destination rejected')

    def report_delivery(self, base, payload):
        hostname = urlparse(base).hostname or ''
        if hostname == 'mangadex.org' or hostname.endswith('.mangadex.org'): return
        with self.report_lock:
            disabled = self.report_failures >= 2
        if not disabled:
            try:
                response = self.client.post('https://api.mangadex.network/report', json=payload,
                                            headers={'Content-Type': 'application/json'}, timeout=4)
                if response.is_success: return
            except httpx.TransportError:
                pass
        with self.report_lock:
            self.report_failures += int(not disabled)
            with (self.auto / 'pending-delivery-reports.jsonl').open('a') as stream:
                stream.write(json.dumps(payload) + '\n')

    def saved_page(self, cid, index, filename):
        cached = self.state.db.execute('SELECT record FROM pages WHERE chapter_id=? AND page_index=?',
                                       (cid, index)).fetchone()
        page = json.loads(cached[0]) if cached else self.legacy_pages.get((cid, filename))
        if page and page['source_filename'] == filename:
            path = self.root / page['asset_path']
            if path.exists() and hash_file(path) == page['sha256']:
                if not cached: self.state.save_page(cid, page)
                return page
        return None

    def download_page(self, cid, work_id, language, index, filename, base, chapter_hash):
        if '/' in filename or filename in ('.', '..'):
            raise ValueError('Invalid provider filename')
        old = self.saved_page(cid, index, filename)
        if old: return old
        url = base.rstrip('/') + '/data-saver/' + chapter_hash + '/' + filename
        temp = self.auto / 'temporary' / f'{cid}-{index:05}.part'
        temp.parent.mkdir(exist_ok=True)
        for attempt in range(3):
            self.image_gate.wait(self.stop)
            started, size, status, cached = time.monotonic(), 0, 0, False
            try:
                with self.client.stream('GET', url) as response:
                    status = response.status_code
                    if status == 403:
                        self.halt(f'Image HTTP {status}; {response.headers.get("retry-after", "no retry guidance")}')
                        raise Halt(self.halt_reason)
                    response.raise_for_status()
                    cached = response.headers.get('x-cache', '').startswith('HIT')
                    if int(response.headers.get('content-length', 0)) > 64 * 1024 * 1024:
                        raise ValueError('Image exceeds 64 MiB cap')
                    with temp.open('wb') as stream:
                        for chunk in response.iter_bytes(128 * 1024):
                            if self.stop.is_set(): raise Halt('Stopped')
                            size += len(chunk)
                            if size > 64 * 1024 * 1024: raise ValueError('Image exceeds body cap')
                            self.budget.consume(len(chunk)); stream.write(chunk)
                        stream.flush(); os.fsync(stream.fileno())
                with warnings.catch_warnings():
                    warnings.simplefilter('error', Image.DecompressionBombWarning)
                    with Image.open(temp) as image:
                        image.load(); width, height, fmt = image.width, image.height, image.format
                        if width < 20 or height < 20: raise ValueError('Image dimensions too small')
                digest = hash_file(temp)
                extension = {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp', 'GIF': '.gif', 'AVIF': '.avif'}.get(fmt, '.img')
                asset = self.root / 'assets/sha256' / digest[:2] / (digest + extension)
                asset.parent.mkdir(parents=True, exist_ok=True)
                with self.assets_lock:
                    if asset.exists():
                        if hash_file(asset) != digest: raise ValueError('Stored asset checksum mismatch')
                        temp.unlink()
                    else: temp.replace(asset)
                page = {'page_id': f'md:{cid}:p{index:04}', 'page_index_1based': index,
                    'work_id': 'mangadex:' + work_id, 'chapter_id': cid, 'language_metadata': language,
                    'visual_language_verified': False, 'source_quality': 'data-saver_provider_compressed',
                    'source_filename': filename, 'source_url': url,
                    'asset_path': asset.relative_to(self.root).as_posix(), 'sha256': digest,
                    'bytes': asset.stat().st_size, 'width': width, 'height': height, 'format': fmt,
                    'decoded': True, 'acquired_at': utc_now(), 'visual_review': 'not_viewed',
                    'human_approved': False, 'semantic_review': 'not_run'}
                self.state.save_page(cid, page)
                self.image_gate.feedback(True)
                self.report_delivery(base, {'url': url, 'success': True, 'cached': cached, 'bytes': size,
                    'duration': round((time.monotonic() - started) * 1000)})
                self.event('page_complete', chapter=cid, index=index, bytes=size, sha256=digest)
                self.network_failures = 0
                return page
            except (LimitReached, Halt):
                raise
            except (httpx.TransportError, httpx.HTTPStatusError) as error:
                self.event('page_error', chapter=cid, index=index, status=status,
                           error=type(error).__name__, attempt=attempt + 1)
                self.report_delivery(base, {'url': url, 'success': False, 'cached': False, 'bytes': size,
                    'duration': round((time.monotonic() - started) * 1000)})
                if status == 429:
                    self.image_gate.feedback(False, status=status)
                    self.source_cooldown(error.response.headers)
                    if attempt < 2: continue
                    self.halt('Image HTTP 429 after bounded cooldown retries; checkpoint saved')
                    raise Halt(self.halt_reason) from error
                retryable = isinstance(error, httpx.TransportError) or status in (400, 408) or status >= 500
                if not retryable: raise
                self.image_gate.feedback(False, status=status)
                self.network_failures += 1
                if self.network_failures >= 5:
                    self.halt('Repeated image transport failures; checkpoint saved')
                    raise Halt(self.halt_reason) from error
                if attempt == 2: raise
                if self.stop.wait(2 ** (attempt + 1)): raise Halt('Stopped')
        raise RuntimeError('Image retries exhausted')

    def acquire(self, job):
        cid = job['id']; resource = json.loads(job['resource']); attributes = resource['attributes']
        delivery, receipt = self.json_get('/at-home/server/' + cid, ttl=600)
        base, chapter = delivery['baseUrl'], delivery['chapter']
        self.validate_delivery(base)
        filenames = chapter.get('dataSaver', [])
        if not filenames: raise ValueError('No downloadable chapter images')
        for index, filename in enumerate(filenames, 1):
            self.download_page(cid, job['work_id'], attributes['translatedLanguage'], index,
                               filename, base, chapter['hash'])
        pages = self.state.chapter_pages(cid)
        expected = list(range(1, len(filenames) + 1))
        selected = [p for p in pages if p['page_index_1based'] in expected
                    and p['source_filename'] == filenames[p['page_index_1based'] - 1]]
        if [p['page_index_1based'] for p in selected] != expected:
            raise ValueError('Page order/completeness check failed')
        manifest = {'work_id': 'mangadex:' + job['work_id'], 'chapter_id': cid,
            'language': attributes['translatedLanguage'], 'title': attributes.get('title'),
            'chapter_label': attributes.get('chapter'), 'volume_label': attributes.get('volume'),
            'chapter_revision': attributes.get('version'), 'chapter_updated_at': attributes.get('updatedAt'),
            'scanlation_groups': [{'id': r['id'], 'name': r.get('attributes', {}).get('name')}
                for r in resource.get('relationships', []) if r['type'] == 'scanlation_group'],
            'edition_scope': 'this_language_group_release_revision_only',
            'expected_page_count_delivery': len(filenames), 'expected_page_count_chapter_metadata': attributes.get('pages'),
            'pages': selected, 'status': 'complete', 'failure': None,
            'downloaded_bytes': sum(p['bytes'] for p in selected), 'delivery_receipt': receipt,
            'image_quality': 'data-saver_provider_compressed_decoded_no_OCR_quality_claim',
            'alignment_status': 'not_run', 'human_approved': False,
            'rights': 'local_private_research_only; redistribution_not_established', 'acquired_at': utc_now()}
        # Shared legacy-compatible manifest permits existing research tools to read completed downloads.
        atomic_json(self.root / 'normalized/acquisitions' / (cid + '.json'), manifest)
        self.state.finish(cid, 'complete')
        LOG.info('Complete %s %s chapter=%s pages=%d', job['work_id'], attributes['translatedLanguage'],
                 attributes.get('chapter'), len(filenames))

    def worker(self):
        while not self.stop.is_set():
            job = self.state.claim(self.chapter_plan)
            if not job:
                if self.discovery_done.is_set(): return
                self.stop.wait(1); continue
            try:
                self.acquire(job)
            except (Halt, LimitReached) as error:
                self.state.finish(job['id'], 'partial', str(error)); self.halt(str(error)); return
            except Exception as error:
                status = error.response.status_code if isinstance(error, httpx.HTTPStatusError) else None
                state = 'unavailable' if status in (404, 410) else 'requires_access' if status == 401 else 'partial'
                self.state.finish(job['id'], state, type(error).__name__ + ': ' + str(error))
                self.event('chapter_partial', chapter=job['id'], error=type(error).__name__, detail=str(error))
                LOG.warning('Chapter %s partial: %s', job['id'], type(error).__name__)

    def write_status(self, final=False):
        states = dict(self.state.db.execute('SELECT state,count(*) FROM jobs GROUP BY state').fetchall())
        works = self.state.db.execute('SELECT count(*) FROM works').fetchone()[0]
        complete_works = self.state.db.execute("SELECT count(DISTINCT work_id) FROM jobs WHERE state='complete'").fetchone()[0]
        pages = self.state.db.execute('SELECT count(*) FROM pages').fetchone()[0]
        free = os.statvfs(self.root).f_bavail * os.statvfs(self.root).f_frsize
        value = {'pid': os.getpid(), 'started_at': self.started_at, 'updated_at': utc_now(),
            'state': 'stopped' if self.stop.is_set() else 'finished' if final else 'running',
            'halt_reason': self.halt_reason, 'discovery_finished': self.discovery_complete,
            'discovery_worker_done': self.discovery_done.is_set(),
            'candidate_metadata_stored': self.candidate_metadata_count,
            'candidate_metadata_total': self.candidate_metadata_total,
            'works_screened': works, 'works_with_complete_release': complete_works,
            'chapter_jobs': states, 'edition_page_records': pages,
            'new_image_transfer_bytes_this_run': self.budget.received, 'free_storage_bytes': free,
            'reserve_bytes': self.budget.reserve_bytes, 'workers': self.args.workers,
            'image_rps_ceiling': self.args.image_rps,
            'image_rps_current': round(self.image_gate.current_rps, 3),
            'image_rps_learned_ceiling': self.image_gate.snapshot()['learned_ceiling'],
            'image_pace_policy': self.image_gate.snapshot(),
            'api_rps_current': round(self.api_gate.current_rps, 3),
            'api_rps_ceiling': self.api_ceiling,
            'quality': 'data-saver_provider_compressed', 'human_approved': 0,
            'semantic_quality_assessed': False, 'last_control': 'user_requested_background_run_wait_for_manual_check'}
        if self.args.audit_ja_vi:
            value['audit_work_records'] = sum(1 for _ in (self.audit_dir / 'works').glob('*.json'))
            atomic_json(self.audit_dir / 'status.json', value)
            return value
        if self.chapter_plan is not None:
            value['planned_chapter_jobs'] = dict(self.state.db.execute(
                'SELECT state,count(*) FROM jobs WHERE id IN (SELECT value FROM json_each(?)) GROUP BY state',
                (self.chapter_plan,)).fetchall())
        atomic_json(self.auto / 'status.json', value)
        # A portable metadata list; no manga text, raw contacts or assets are exported to Git.
        if final or time.monotonic() - self.last_catalog_export >= 60:
            records = []
            for row in self.state.db.execute('SELECT record FROM works'):
                record = json.loads(row[0]); selection = dict(record['selection'])
                selection.pop('chapter_resources', None); record['selection'] = selection; records.append(record)
            atomic_json(self.auto / 'catalog.json', records)
            self.last_catalog_export = time.monotonic()
        return value

    def load_chapter_plan(self):
        ids = json.loads(Path(self.args.chapter_plan).read_text())
        if not isinstance(ids, list) or not ids or any(not isinstance(cid, str) for cid in ids):
            raise ValueError('Chapter plan must be a nonempty JSON array of release IDs')
        ids = list(dict.fromkeys(str(uuid.UUID(cid)) for cid in ids))
        requested = set(ids)
        releases = {}
        for path in sorted((self.audit_dir / 'works').glob('*.json')):
            record = json.loads(path.read_text())
            selection = record['selection']
            if selection.get('pair') != ['ja', 'vi']:
                continue
            if record.get('audit_ratings') != self.args.ratings:
                continue
            for chapter in selection['chapter_resources']:
                if chapter['id'] in requested:
                    releases[chapter['id']] = (record['source_work_id'], chapter)
        if requested - releases.keys():
            raise ValueError('Chapter plan has releases missing from the matching JA–VI audit')
        with self.state.db:
            self.state.db.execute('BEGIN IMMEDIATE')
            for order, cid in enumerate(ids):
                work_id, chapter = releases[cid]
                self.state.db.execute('''INSERT INTO jobs(id,work_id,resource,wave,tier,ordinal,updated_at)
                    VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING''',
                    (cid, work_id, json.dumps(chapter, ensure_ascii=False), 0, 0, order, utc_now()))
        self.chapter_plan = json.dumps(ids)
        self.state.db.execute("UPDATE jobs SET state='pending' WHERE state IN ('active','partial')"
                              " AND id IN (SELECT value FROM json_each(?))", (self.chapter_plan,))

    def run(self):
        if self.args.chapter_plan:
            self.load_chapter_plan()
        elif not self.args.audit_ja_vi:
            self.state.db.execute("UPDATE jobs SET state='pending' WHERE state IN ('active','partial')")
        if self.args.audit_ja_vi:
            def interrupt(signum, _frame): self.halt('Signal ' + str(signum) + '; resume supported')
            signal.signal(signal.SIGTERM, interrupt); signal.signal(signal.SIGINT, interrupt)
            self.write_status()
            self.discovery()
            self.write_status(final=True)
            self.client.close()
            return 2 if self.halt_reason else 0
        atomic_json(self.auto / 'run-config.json', {'started_at': self.started_at, **vars(self.args),
            'script_sha256': hash_file(Path(__file__)),
            'no_original_language_filter': True, 'API_rate_requests_per_second': self.api_ceiling,
            'API_start_requests_per_second': min(API_RPS_START, self.api_ceiling),
            'at_home_minimum_spacing_seconds': 2.1, 'quality': 'data-saver',
            'scope': ('explicit audited JA–VI chapter plan' if self.chapter_plan is not None
                      else 'available stable-group continuous JA–VI or EN–VI ranges')})
        def interrupt(signum, _frame): self.halt('Signal ' + str(signum) + '; resume supported')
        signal.signal(signal.SIGTERM, interrupt); signal.signal(signal.SIGINT, interrupt)
        self.write_status()
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.args.workers + 1) as executor:
            if self.chapter_plan is not None:
                self.discovery_done.set()
            scanner = executor.submit(self.discovery if self.chapter_plan is None else lambda: None)
            workers = [executor.submit(self.worker) for _ in range(self.args.workers)]
            while not (scanner.done() and all(worker.done() for worker in workers)):
                time.sleep(10)
                for worker in workers:
                    if worker.done() and worker.exception() is not None:
                        self.halt('Worker failed: ' + type(worker.exception()).__name__)
                self.write_status()
            for future in [scanner, *workers]:
                try: future.result()
                except Exception as error:
                    self.halt(type(error).__name__ + ': ' + str(error)); LOG.exception('Worker failed')
        final = self.write_status(final=True)
        self.client.close()
        LOG.info('Stopped: %s', json.dumps(final, ensure_ascii=False))
        return 2 if self.halt_reason else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, help='Local research directory outside Git')
    parser.add_argument('--workers', type=int, choices=range(1, 41), default=6)
    parser.add_argument('--reserve-gib', type=float, default=20, help='Keep this much storage free for other data')
    parser.add_argument('--max-download-gib', type=float, default=72, help='Bound new image traffic per invocation')
    parser.add_argument('--image-rps', type=float, default=3, help='Shared image request start rate')
    parser.add_argument('--ratings', nargs='+', choices=['safe', 'suggestive'], default=['safe', 'suggestive'])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--audit-ja-vi', action='store_true', help='Inspect JA–VI metadata without requesting images')
    mode.add_argument('--chapter-plan', help='Download only the listed audited release IDs')
    args = parser.parse_args()
    if args.reserve_gib < 1 or args.max_download_gib <= 0 or not 0 < args.image_rps <= 40:
        parser.error('reserve must be >=1 GiB; download budget positive; image rate in (0,40]')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    logging.getLogger('httpx').setLevel(logging.WARNING)
    try:
        return Collector(args).run()
    except BlockingIOError:
        LOG.error('A collector already owns this output directory'); return 2
    except Exception:
        LOG.exception('Collector failed before start'); return 2


if __name__ == '__main__':
    raise SystemExit(main())
