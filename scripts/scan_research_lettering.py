#!/usr/bin/env python3
"""Audit saved OCR regions for Reader lettering without exporting images or text."""

import argparse
import hashlib
import heapq
import json
import multiprocessing
from pathlib import Path
import random
import sqlite3
import sys
import time
from collections import Counter

import cv2
import numpy as np
from PIL import Image, ImageOps

from manga_translator.lettering_weight import dark_lettering_appearance

KINDS = ("bold", "bold_italic", "plain_italic")
IMAGE_SUFFIXES = {".avif", ".bmp", ".gif", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}
CHECKPOINT_INTERVAL = 64


def find_lines(ocr, image):
    height, width = image.shape
    for index, region in enumerate(ocr["regions"]):
        if region.get("recognition_score", 0) < .75:
            continue
        points = np.rint(region["polygon_px"]).astype(np.int32)
        x, y, w, h = cv2.boundingRect(points)
        if not (18 <= h <= 96 and 2.8 * h <= w <= .72 * width
                and x >= 6 and y >= 6 and x + w + 6 <= width and y + h + 6 <= height):
            continue
        if abs(int(points[0, 1]) - int(points[1, 1])) > h * .10:
            continue
        crop = image[y - 6:y + h + 6, x - 6:x + w + 6]
        guide = np.zeros(crop.shape, np.uint8)
        cv2.fillPoly(guide, [points - (x - 6, y - 6)], 1)
        ring = crop[guide == 0]
        if not ring.size or np.percentile(ring, 15) < 225:
            continue
        glyphs = (guide > 0) & (crop < 100)
        appearance = dark_lettering_appearance(glyphs, h)
        if appearance is None:
            continue
        kind, metrics = appearance
        weight, slant, agreement = metrics
        score = slant * agreement if kind == "plain_italic" else weight + (slant * .12 if kind == "bold_italic" else 0)
        yield kind, score, {
            "region": index, "bounds": [x, y, w, h], "weight": weight,
            "slant": slant, "agreement": agreement, "kind": kind,
        }


def inspect_page(path, assets, asset_index=None):
    digest = None
    try:
        raw = path.read_bytes()
        ocr = json.loads(raw)
        digest = ocr["sha256"]
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            return path.stem, None, {"invalid_record": 1}, []
        if ocr["route"] != "latin":
            return path.stem, digest, {"unsupported_route": 1}, []
        if asset_index is None:
            source = next((assets / digest[:2]).glob(f"{digest}.*"), None)
        else:
            source = asset_index.get(digest)
        if source is None:
            return path.stem, digest, {"missing_image": 1}, []
        with Image.open(source) as im:
            image = np.asarray(ImageOps.exif_transpose(im).convert("L"))
        if image.shape != (ocr["height"], ocr["width"]):
            return path.stem, digest, {"dimension_mismatch": 1}, []
        counts = Counter(pages=1)
        best = {}
        for kind, score, row in find_lines(ocr, image):
            counts[kind] += 1
            if kind not in best or score > best[kind][0]:
                best[kind] = (score, row)
        ocr_hash = hashlib.sha256(raw).hexdigest() if best else None
        for score, row in best.values():
            row.update(asset=digest, ocr_id=path.stem, ocr_sha256=ocr_hash, score=score)
        return path.stem, digest, counts, [row for _, row in best.values()]
    except (OSError, ValueError, KeyError, TypeError, cv2.error, Image.DecompressionBombError):
        return path.stem, digest if isinstance(digest, str) else None, {"invalid_record": 1}, []


def add_candidates(highest, rows, shortlist):
    for row in rows:
        queue = highest[row["kind"]]
        item = (row["score"], row["ocr_id"], row)
        if len(queue) < shortlist:
            heapq.heappush(queue, item)
        else:
            heapq.heappushpop(queue, item)


def ranked_candidates(highest):
    return {kind: [row for _, _, row in sorted(rows, reverse=True)] for kind, rows in highest.items()}


def scan(root, limit, seed, shortlist):
    paths = sorted((root / "processing/ocr").glob("*/*.json"))
    random.Random(seed).shuffle(paths)
    assets = root / "assets/sha256"
    counts = Counter()
    highest = {kind: [] for kind in KINDS}
    for path in paths:
        if counts["pages"] >= limit:
            break
        counts["ocr_examined"] += 1
        _, _, metrics, rows = inspect_page(path, assets)
        counts.update(metrics)
        add_candidates(highest, rows, shortlist)
        if metrics.get("pages") and counts["pages"] % 64 == 0:
            print(f"Scanned {counts['pages']}/{limit} pages", file=sys.stderr)
    return {"seed": seed, "counts": dict(counts),
            "candidates": ranked_candidates(highest)}


def initialize_worker(asset_index):
    global worker_assets
    worker_assets = asset_index
    cv2.setNumThreads(1)


def scan_job(path):
    return inspect_page(path, None, worker_assets)


def write_report(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    temporary.replace(path)


def scan_full(root, workers, shortlist, checkpoint):
    import fcntl
    from contextlib import closing

    checkpoint.mkdir(parents=True, exist_ok=True)
    with (checkpoint / "scan.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise SystemExit(f"A scan already holds {checkpoint / 'scan.lock'}") from exc
        with closing(sqlite3.connect(checkpoint / "scan.sqlite3")) as db:
            return scan_checkpoint(root, workers, shortlist, checkpoint, db)


def scan_checkpoint(root, workers, shortlist, checkpoint, db):
    ocr_root = root / "processing/ocr"
    assets = root / "assets/sha256"
    if not ocr_root.is_dir() or not assets.is_dir():
        raise SystemExit(f"Expected processing/ocr and assets/sha256 under {root}")
    paths = sorted(ocr_root.glob("*/*.json"))
    if not paths:
        raise SystemExit(f"No OCR records under {ocr_root}")

    by_digest = {}
    for source in sorted(assets.glob("*/*")):
        if source.suffix.lower() in IMAGE_SUFFIXES and len(source.stem) == 64:
            by_digest.setdefault(source.stem, source)

    with db:
        db.execute("CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS results (ocr_id TEXT PRIMARY KEY, asset TEXT, metrics TEXT, candidates TEXT)")
        identity = json.dumps({"version": 2, "root": str(root.resolve())})
        db.execute("INSERT OR IGNORE INTO metadata VALUES ('scan', ?)", (identity,))
        if db.execute("SELECT value FROM metadata WHERE key = 'scan'").fetchone()[0] != identity:
            raise SystemExit(f"Checkpoint belongs to a different data root or scan version: {checkpoint}")

    completed_ids = set()
    ocr_assets = set()
    scanned_assets = set()
    counts = Counter()
    highest = {kind: [] for kind in KINDS}

    def collect(ocr_id, digest, metrics, rows):
        completed_ids.add(ocr_id)
        if digest in by_digest:
            ocr_assets.add(digest)
        if metrics.get("pages"):
            scanned_assets.add(digest)
        counts.update(metrics)
        add_candidates(highest, rows, shortlist)

    current_ids = {path.stem for path in paths}
    for ocr_id, digest, metrics, rows in db.execute("SELECT * FROM results"):
        if ocr_id in current_ids:
            collect(ocr_id, digest, json.loads(metrics), json.loads(rows))
    pending = [path for path in paths if path.stem not in completed_ids]
    resumed_records = len(completed_ids)
    started = time.monotonic()

    def snapshot(state):
        elapsed = time.monotonic() - started
        status = {
            "state": state, "workers": workers, "ocr_records": len(paths),
            "resumed_records": resumed_records, "inventory_assets": len(by_digest),
            "assets_with_ocr_seen": len(ocr_assets), "assets_scanned": len(scanned_assets),
            "counts": {"ocr_examined": len(completed_ids), **counts},
            "elapsed_seconds": round(elapsed, 1),
            "records_per_second": round((len(completed_ids) - resumed_records) / max(elapsed, .01), 2),
        }
        if state == "complete":
            status["assets_without_ocr"] = len(by_digest) - len(ocr_assets)
        write_report(checkpoint / "status.json", status)
        return status

    def save(batch):
        with db:
            db.executemany("INSERT INTO results VALUES (?, ?, ?, ?)", [
                (ocr_id, digest, json.dumps(metrics), json.dumps(rows))
                for ocr_id, digest, metrics, rows in batch
            ])
        for result in batch:
            collect(*result)
        snapshot("running")
        batch.clear()

    snapshot("running")
    if pending:
        context = multiprocessing.get_context("spawn")
        with context.Pool(workers, initialize_worker, (by_digest,)) as pool:
            batch = []
            for result in pool.imap_unordered(scan_job, pending, chunksize=4):
                batch.append(result)
                if len(batch) == CHECKPOINT_INTERVAL:
                    save(batch)
            if batch:
                save(batch)

    report = {**snapshot("finishing"), "state": "complete",
              "assets_without_ocr": len(by_digest) - len(ocr_assets),
              "candidates": ranked_candidates(highest)}
    write_report(checkpoint / "candidates.json", report)
    snapshot("complete")
    return report


def verify(root, manifest, limit, previews):
    """Run Reader cleanup and render against source-hash-matched local samples."""
    from types import SimpleNamespace

    from PyQt6.QtWidgets import QApplication

    from desktop_qt_ui import mangat_lettering as reader
    from manga_translator.reader_text import ReaderBalloons, flat_dialogue_cleanup

    app = QApplication.instance() or QApplication(["MangaT lettering audit"])
    if previews:
        previews.mkdir(parents=True, exist_ok=True)
    results = []
    for kind, rows in json.loads(manifest.read_text())["candidates"].items():
        for row in rows[:limit]:
            record = dict(row)
            results.append(record)
            digest, ocr_id = row["asset"], row["ocr_id"]
            if any(len(key) != 64 or any(c not in "0123456789abcdef" for c in key) for key in (digest, ocr_id)):
                raise ValueError("Invalid asset or OCR identifier")
            ocr = root / "processing/ocr" / ocr_id[:2] / f"{ocr_id}.json"
            asset = next((root / "assets/sha256" / digest[:2]).glob(f"{digest}.*"), None)
            if (not ocr.is_file() or asset is None
                    or hashlib.sha256(ocr.read_bytes()).hexdigest() != row["ocr_sha256"]
                    or hashlib.sha256(asset.read_bytes()).hexdigest() != digest):
                record["result"] = "missing_or_stale"
                continue
            with Image.open(asset) as im:
                rgb = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))
            regions = json.loads(ocr.read_bytes())["regions"]
            polygon = np.rint(regions[row["region"]]["polygon_px"]).astype(np.int32)
            x, y, w, h = cv2.boundingRect(polygon)
            left, top = max(0, x - 26), max(0, y - 26)
            source = rgb[top:y + h + 26, left:x + w + 26].copy()
            points = polygon - (left, top)
            guide = np.zeros(source.shape[:2], np.uint8)
            cv2.fillPoly(guide, [points], 255)
            cleanup = cv2.dilate(guide, np.ones((9, 9), np.uint8))
            neighboring_ink = np.zeros_like(guide)
            for index, other in enumerate(regions):
                if index != row["region"]:
                    nearby = np.rint(other["polygon_px"]).astype(np.int32) - (left, top)
                    cv2.fillPoly(neighboring_ink, [nearby], 1)
            neighboring_ink = (neighboring_ink > 0) & (source.min(axis=2) < 185)
            balloons = ReaderBalloons(np.ones_like(guide))
            cleaned, _, changed = flat_dialogue_cleanup(
                source, cleanup, balloons, [SimpleNamespace(lines=[points])],
            )
            dark = (source.min(axis=2) < 100) & (guide > 0)
            leftovers = dark & (cleaned.min(axis=2) < 185)
            if (not dark.any() or leftovers.sum() / dark.sum() > .02
                    or np.any(changed & (cleanup == 0))
                    or np.any(cleaned[neighboring_ink] != source[neighboring_ink])):
                record["result"] = "cleanup_uncertain"
                continue
            text = "CHÚ Ý NHÉ"
            data = dict(
                lines=[points.tolist()], center=(x - left + w / 2, y - top + h / 2),
                render_box_rect_local=(-w / 2, -.54 * h, w / 2, .54 * h),
                texts=[text], translation=text, target_lang="VIN", font_family="Patrick Hand",
                font_size=max(13, int(h * .92)), direction="h", fg_colors=(20, 20, 20),
            )
            region = reader._region(0, data, source.shape[1], source.shape[0])
            page = reader.LetteringPage(source, cleaned, cleaned, (region,), {})
            appearance, ink = reader.inspect_lettering(page, region)
            if appearance != kind:
                record["result"] = "detection_unconfirmed"
                continue
            style = reader.candidate_styles(page, region, appearance)[0]
            try:
                draft, revised = reader.preview_lettering(page, region, style, ink)
            except ValueError:
                record["result"] = "no_readable_fit"
                continue
            if revised["translation"] != text or "translation_rich" not in revised:
                record["result"] = "style_not_applied"
                continue
            x0, y0, x1, y1 = region.bounds
            neighbor = neighboring_ink[y0:y1, x0:x1]
            if np.any(draft[neighbor] != source[y0:y1, x0:x1][neighbor]):
                record["result"] = "neighbor_collision"
                continue
            record.update(result="rendered", style=style, font_size=revised["font_size"])
            if previews:
                rendered = cleaned.copy()
                rendered[y0:y1, x0:x1] = draft
                comparison = np.concatenate((source, cleaned, rendered), axis=0)
                Image.fromarray(comparison).save(previews / f"{kind}-{digest[:12]}-{row['region']}.png")
    # Keep the offscreen application alive through all rendering calls.
    app.processEvents()
    return {"counts": dict(Counter(row["result"] for row in results)), "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--limit", type=int, default=256)
    parser.add_argument("--seed", type=int, default=20261205)
    parser.add_argument("--shortlist", type=int, default=24)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true", help="Audit every saved OCR record on a Linux data root")
    mode.add_argument("--verify", type=Path, metavar="CANDIDATES_JSON")
    parser.add_argument("--workers", type=int, default=1, help="Parallel page readers for --full")
    parser.add_argument("--checkpoint", type=Path, help="Resumable output directory for --full")
    parser.add_argument("--previews", type=Path, help="Optional local directory for comparison images")
    args = parser.parse_args()
    if min(args.limit, args.shortlist, args.workers) < 1:
        parser.error("limit, shortlist and workers must be positive")
    if args.full and args.checkpoint is None:
        parser.error("--full requires --checkpoint")
    if not args.full and (args.checkpoint or args.workers > 1):
        parser.error("--checkpoint and parallel workers require --full")
    cv2.setNumThreads(1)
    if args.full:
        scan_full(args.root, args.workers, args.shortlist, args.checkpoint)
        return
    result = verify(args.root, args.verify, args.shortlist, args.previews) if args.verify else scan(
        args.root, args.limit, args.seed, args.shortlist,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
