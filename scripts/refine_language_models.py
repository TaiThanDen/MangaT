#!/usr/bin/env python3
"""Create independent VietOCR/Manga OCR drafts from existing detected regions."""
import argparse
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import signal
import sqlite3
import time

from PIL import Image
from process_mangadex import Budget, atomic_json, digest, inside, now
from refine_vietnamese_ocr import crop_line, normalized

STOP = False
MODELS = {}


def model(language, models):
    import torch
    torch.set_num_threads(1)
    if language not in MODELS:
        if language == 'vi':
            import yaml
            from vietocr.tool.predictor import Predictor
            config_dir = models.parent / 'tools/vietocr/config'
            cfg = yaml.safe_load((config_dir / 'base.yml').read_text())
            cfg.update(yaml.safe_load((config_dir / 'vgg-transformer.yml').read_text()))
            cfg['weights'] = str(models / 'vietocr/vgg_transformer.pth')
            cfg['device'] = 'cpu'
            cfg['cnn']['pretrained'] = False
            MODELS[language] = Predictor(cfg).predict
        else:
            from manga_ocr import MangaOcr
            MODELS[language] = MangaOcr(str(models / 'manga-ocr-base'), force_cpu=True)
    return MODELS[language]


def main():
    global STOP
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--models', type=Path, required=True)
    parser.add_argument('--watch', action='store_true')
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--reserve-gib', type=float, default=20)
    args = parser.parse_args()
    if args.reserve_gib < 0:
        parser.error('reserve must be non-negative')
    root = args.root.resolve()
    output = root / 'processing/language-models'
    output.mkdir(parents=True, exist_ok=True)
    with (output / 'processor.lock').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        db = sqlite3.connect(output / 'state.sqlite3')
        db.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, output TEXT, error TEXT)')
        db.commit()
        base = sqlite3.connect(f"file:{root / 'processing/state.sqlite3'}?mode=ro", uri=True)
        base.row_factory = sqlite3.Row
        budget = Budget(output, args.reserve_gib * 1024**3, 2 * 1024**3)
        def stop(signum, frame):
            global STOP
            STOP = True
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        count = 0
        last_error = None
        while not STOP:
            budget.check()
            known = {row[0] for row in db.execute('SELECT id FROM jobs')}
            rows = base.execute("""SELECT j.id,j.output,j.asset,c.language,group_concat(p.page_id) AS page_ids
                FROM jobs j JOIN pages p ON p.job=j.id JOIN chapters c ON c.id=p.chapter
                WHERE j.status='complete' AND c.language IN ('ja','vi')
                GROUP BY j.id,c.language ORDER BY j.priority""").fetchall()
            processed = False
            for row in rows:
                key = digest(['language-models-1', row['id'], row['language']])
                if key in known:
                    continue
                if row['language'] == 'ja' and not any((args.models / 'manga-ocr-base').glob('*.safetensors')) and not any((args.models / 'manga-ocr-base').glob('*.bin')):
                    continue
                if STOP:
                    break
                try:
                    source_path = inside(root / 'processing', row['output'])
                    raw = source_path.read_bytes()
                    source = json.loads(raw)
                    asset = Path(row['asset']).resolve()
                    if not asset.is_relative_to(root):
                        raise ValueError('asset outside root')
                    data = asset.read_bytes()
                    if hashlib.sha256(data).hexdigest() != source['sha256']:
                        raise ValueError('asset hash mismatch')
                    with Image.open(io.BytesIO(data)) as original:
                        if original.width * original.height > 80000000:
                            raise ValueError('image too large')
                        image = original.convert('RGB')
                    recognize = model(row['language'], args.models)
                    lines = []
                    for region in source['regions']:
                        crop, bounds = crop_line(image, region['polygon_px'])
                        text = recognize(crop)
                        lines.append({'region_id': region['id'], 'polygon_px': region['polygon_px'],
                            'first_pass_text': region['text'], 'model_text': text, 'crop_bounds_px': bounds,
                            'engines_disagree': normalized(text) != normalized(region['text']),
                            'human_approved': False})
                    result = {'schema': 'language-models-1', 'source_ocr': row['output'],
                        'source_ocr_sha256': hashlib.sha256(raw).hexdigest(), 'asset_sha256': source['sha256'],
                        'page_ids': row['page_ids'].split(','), 'edition_language': row['language'],
                        'original_language': None, 'engine': 'vietocr' if row['language'] == 'vi' else 'manga-ocr',
                        'lines': lines, 'reading_order': 'unresolved', 'human_approved': False, 'created_at': now()}
                    relative = f'results/{key[:2]}/{key}.json'
                    budget.write(output / relative, result)
                    db.execute('INSERT INTO jobs VALUES(?,?,NULL)', (key, relative))
                except Exception as error:
                    db.execute('INSERT INTO jobs VALUES(?,NULL,?)', (key, str(error)[:1000]))
                    last_error = str(error)[:1000]
                    STOP = True
                db.commit()
                count += 1
                processed = True
                atomic_json(output / 'status.json', {'pid': os.getpid(), 'state': 'running',
                    'processed_this_run': count, 'updated_at': now(),
                    'counts': dict(db.execute("SELECT CASE WHEN error IS NULL THEN 'complete' ELSE 'failed' END,count(*) FROM jobs GROUP BY error IS NULL"))})
                if args.limit and count >= args.limit:
                    break
            if args.limit and count >= args.limit or not args.watch:
                break
            if not processed:
                time.sleep(15)
        atomic_json(output / 'status.json', {'pid': os.getpid(), 'state': 'stopped', 'processed_this_run': count, 'updated_at': now(), 'stop_reason': last_error})
        base.close()
        db.close()


if __name__ == '__main__':
    main()
