#!/usr/bin/env python3
"""Resumable independent language-model opinions for existing OCR results."""
import argparse
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
from concurrent.futures.process import BrokenProcessPool
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import signal
import sqlite3
import time

from process_mangadex import atomic_json, now
from refine_vietnamese_ocr import OversizedLineCrop, crop_line, normalized

STOP = False
MODELS = {}


def stop(_sig, _frame):
    global STOP
    STOP = True


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(task):
    from PIL import Image
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1) if not MODELS else None
    language = task['language']
    if language not in MODELS:
        if MODELS:
            import gc
            MODELS.clear()
            gc.collect()
        if language == 'vi':
            import yaml
            from vietocr.tool.predictor import Predictor
            configs = Path(task['models']).parent / 'tools/vietocr/config'
            cfg = yaml.safe_load((configs / 'base.yml').read_text())
            cfg.update(yaml.safe_load((configs / 'vgg-transformer.yml').read_text()))
            cfg['weights'] = str(Path(task['models']) / 'vietocr/vgg_transformer.pth')
            cfg['device'] = 'cpu'
            cfg['cnn']['pretrained'] = False
            MODELS[language] = Predictor(cfg).predict
        else:
            from manga_ocr import MangaOcr
            MODELS[language] = MangaOcr(str(Path(task['models']) / 'manga-ocr-base'), force_cpu=True)
    raw = Path(task['source']).read_bytes()
    original = json.loads(raw)
    data = Path(task['asset']).read_bytes()
    if sha(data) != original['sha256']:
        raise ValueError('asset SHA-256 mismatch')
    with Image.open(io.BytesIO(data)) as source:
        if source.width * source.height > 80_000_000:
            raise ValueError('image exceeds 80 megapixel limit')
        image = source.convert('RGB')
    lines = []
    for region in original['regions']:
        polygon = region['polygon_px']
        crop_method = 'bounding_box'
        try:
            crop, bounds = crop_line(image, polygon)
        except OversizedLineCrop as exc:
            if language != 'ja':
                raise
            from reread_japanese_regions import crop_polygon
            crop = crop_polygon(image, polygon)
            bounds = exc.bounds
            crop_method = 'bounded_polygon_oversized_region'
        text = MODELS[language](crop)
        lines.append({'region_id': region['id'], 'polygon_px': polygon,
                      'crop_bounds_px': bounds, 'crop_method': crop_method, 'first_pass_text': region['text'],
                      'second_opinion_text': text,
                      'engines_disagree': normalized(text) != normalized(region['text']),
                      'human_approved': False})
    return {'schema': 'double-check-1', 'source_ocr': task['source'],
            'source_ocr_sha256': sha(raw), 'asset_sha256': original['sha256'],
            'asset': task['asset'], 'edition_language': language,
            'engine': 'vietocr' if language == 'vi' else 'manga-ocr',
            'model_sha256': task['model_sha256'], 'lines': lines,
            'review_needed': not lines or any(x['engines_disagree'] or x['crop_method'] != 'bounding_box' for x in lines),
            'human_approved': False, 'created_at': now()}


def main():
    global STOP
    ap = argparse.ArgumentParser()
    ap.add_argument('--source-db', action='append', required=True)
    ap.add_argument('--models', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--asset-root', type=Path, required=True)
    ap.add_argument('--workers', type=int, default=7)
    ap.add_argument('--reserve-gib', type=float, default=10)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--retry-failed', action='store_true')
    args = ap.parse_args()
    if not 1 <= args.workers <= 16 or args.reserve_gib < 0 or args.limit < 0:
        ap.error('invalid workers, reserve or limit')
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    os.environ['OMP_NUM_THREADS'] = '1'
    os.environ['MKL_NUM_THREADS'] = '1'
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / 'processor.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        db = sqlite3.connect(args.output / 'state.sqlite3')
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, source TEXT, asset TEXT, language TEXT, model_sha256 TEXT, status TEXT, output TEXT, error TEXT)')
        db.execute("UPDATE jobs SET status='pending' WHERE status='running'")
        if args.retry_failed:
            db.execute("UPDATE jobs SET status='pending',error=NULL WHERE status='failed'")
        db.commit()
        weights = {'vi': args.models / 'vietocr/vgg_transformer.pth', 'ja': args.models / 'manga-ocr-base/pytorch_model.bin'}
        hashes = {k: sha(p.read_bytes()) for k, p in weights.items()}
        sources = [sqlite3.connect('file:' + str(Path(p).resolve()) + '?mode=ro', uri=True) for p in args.source_db]
        # A hash-to-language map recovers imported jobs whose page references live in another ledger.
        db.execute('CREATE TEMP TABLE languages (sha TEXT, route TEXT, language TEXT, PRIMARY KEY(sha,route,language)) WITHOUT ROWID')
        for source in sources:
            rows = source.execute("SELECT DISTINCT j.sha,j.route,c.language FROM jobs j JOIN pages p ON p.job=j.id JOIN chapters c ON c.id=p.chapter WHERE c.language IN ('vi','ja','en')")
            db.executemany('INSERT OR IGNORE INTO languages VALUES (?,?,?)', rows)
        db.commit()
        langmap = {}
        for image_sha, route, lang in db.execute('SELECT sha,route,language FROM languages'):
            langmap.setdefault((image_sha, route), set()).add(lang)
        unknown = english = 0
        for dbpath, source in zip(args.source_db, sources):
            base = Path(dbpath).resolve().parent
            for job, image_sha, route, asset, out in source.execute("SELECT id,sha,route,asset,output FROM jobs WHERE status='complete' AND output IS NOT NULL"):
                languages = langmap.get((image_sha, route), set())
                if not languages:
                    unknown += 1
                if 'en' in languages:
                    english += 1
                for lang in languages & {'vi', 'ja'}:
                    asset_path = Path(asset)
                    if not asset_path.is_file():
                        asset_path = args.asset_root / image_sha[:2] / Path(asset).name
                    key = sha((str(base) + ':' + job + ':' + lang + ':' + hashes[lang]).encode())
                    db.execute('INSERT OR IGNORE INTO jobs VALUES (?,?,?,?,?,\'pending\',NULL,NULL)',
                               (key, str(base / out), str(asset_path), lang, hashes[lang]))
            db.commit()
        for source in sources:
            source.close()
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        submitted = 0
        futures = {}
        reason = None
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            while not STOP:
                import shutil
                if shutil.disk_usage(args.output).free < args.reserve_gib * 1024**3:
                    reason = 'free-space reserve reached'
                    break
                available = args.workers - len(futures)
                if args.limit:
                    available = min(available, args.limit - submitted)
                if available > 0:
                    rows = db.execute("SELECT id,source,asset,language,model_sha256 FROM jobs WHERE status='pending' ORDER BY language,id LIMIT ?", (available,)).fetchall()
                    for job, source, asset, lang, model_sha in rows:
                        db.execute("UPDATE jobs SET status='running' WHERE id=?", (job,))
                        task = dict(source=source, asset=asset, language=lang, model_sha256=model_sha, models=str(args.models))
                        futures[pool.submit(check, task)] = job
                        submitted += 1
                    db.commit()
                if not futures:
                    break
                done, _ = wait(futures, timeout=5, return_when=FIRST_COMPLETED)
                for future in done:
                    job = futures.pop(future)
                    try:
                        result = future.result()
                        if shutil.disk_usage(args.output).free < args.reserve_gib * 1024**3:
                            db.execute("UPDATE jobs SET status='pending' WHERE id=?", (job,))
                            reason = 'free-space reserve reached'
                            STOP = True
                            continue
                        target = args.output / 'results' / job[:2] / (job + '.json')
                        atomic_json(target, result)
                        db.execute("UPDATE jobs SET status='complete',output=?,error=NULL WHERE id=?", (str(target.relative_to(args.output)), job))
                    except BrokenProcessPool:
                        db.execute("UPDATE jobs SET status='pending' WHERE id=?", (job,))
                        reason = 'worker process exited unexpectedly'
                        STOP = True
                    except Exception as exc:
                        db.execute("UPDATE jobs SET status='failed',error=? WHERE id=?", (str(exc)[:1000], job))
                    db.commit()
                atomic_json(args.output / 'status.json', {'state': 'running', 'updated_at': now(), 'pid': os.getpid(), 'workers': args.workers, 'counts': dict(db.execute('SELECT status,count(*) FROM jobs GROUP BY status')), 'unclassified_source_jobs': unknown, 'english_source_jobs_skipped': english, 'stop_reason': None})
            for future, job in futures.items():
                future.cancel()
            # In-flight work can be repeated after interruption; outputs are never approved automatically.
        db.execute("UPDATE jobs SET status='pending' WHERE status='running'")
        db.commit()
        atomic_json(args.output / 'status.json', {'state': 'stopped', 'updated_at': now(), 'pid': os.getpid(), 'workers': args.workers, 'counts': dict(db.execute('SELECT status,count(*) FROM jobs GROUP BY status')), 'unclassified_source_jobs': unknown, 'english_source_jobs_skipped': english, 'stop_reason': reason})
        db.close()


if __name__ == '__main__':
    main()
