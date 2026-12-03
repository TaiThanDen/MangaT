#!/usr/bin/env python3
"""Second OCR opinion for completed Vietnamese pages; preserves first-pass results."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import csv
import fcntl
import hashlib
import io
import json
import math
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import time
import unicodedata

from process_mangadex import Budget, atomic_json, digest, encoded, inside, now

VERSION = "vi-refinement-1"
STOP = False


def normalized(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def parse_tsv(value):
    words = []
    confidences = []
    reader = csv.DictReader(io.StringIO(value), delimiter="\t", quoting=csv.QUOTE_NONE)
    if not reader.fieldnames or not {"text", "conf", "level"}.issubset(reader.fieldnames):
        raise ValueError("Tesseract returned malformed TSV instead of OCR records")
    for row in reader:
        text = row.get("text", "").strip()
        if row.get("level") != "5" or not text:
            continue
        confidence = float(row["conf"])
        words.append(text)
        confidences.append(confidence)
    return " ".join(words), round(sum(confidences) / len(confidences), 3) if confidences else None


class OversizedLineCrop(ValueError):
    def __init__(self, bounds):
        super().__init__("line crop exceeds processing limit")
        self.bounds = bounds


def crop_line(image, polygon):
    from PIL import Image, ImageOps
    if len(polygon) < 4 or any(not math.isfinite(float(v)) for p in polygon for v in p):
        raise ValueError("invalid text polygon")
    xs, ys = zip(*polygon)
    bounds = (max(0, math.floor(min(xs)) - 3), max(0, math.floor(min(ys)) - 3),
              min(image.width, math.ceil(max(xs)) + 4), min(image.height, math.ceil(max(ys)) + 4))
    if bounds[2] <= bounds[0] or bounds[3] <= bounds[1]:
        raise ValueError("empty crop")
    if (bounds[2] - bounds[0]) * (bounds[3] - bounds[1]) > 8_000_000:
        raise OversizedLineCrop(bounds)
    crop = image.crop(bounds)
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.Resampling.LANCZOS)
    return ImageOps.expand(crop, border=12, fill="white"), bounds


def refine(task, config):
    from PIL import Image
    root = Path(config["root"])
    raw = inside(root / "processing", task["source"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != task["source_sha"]:
        raise ValueError("first-pass revision changed; rescan instead of mixing revisions")
    original = json.loads(raw)
    asset = inside(root, task["asset"]).read_bytes()
    if hashlib.sha256(asset).hexdigest() != original["sha256"]:
        raise ValueError("source image hash mismatch")
    with Image.open(io.BytesIO(asset)) as source:
        if source.width * source.height > 80_000_000:
            raise ValueError("source exceeds image processing limit")
        image = source.convert("RGB")
    environment = os.environ.copy()
    environment["OMP_THREAD_LIMIT"] = "1"
    if config["library_dir"]:
        environment["LD_LIBRARY_PATH"] = config["library_dir"]
    lines = []
    for region in original["regions"]:
        crop, bounds = crop_line(image, region["polygon_px"])
        buffer = io.BytesIO()
        crop.save(buffer, format="PNG")
        result = subprocess.run([config["tesseract"], "stdin", "stdout", "--tessdata-dir",
            config["tessdata"], "-l", "vie", "--oem", "1", "--psm", "7", "-c", "tessedit_create_tsv=1"],
            input=buffer.getvalue(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env=environment, timeout=20, check=True)
        text, score = parse_tsv(result.stdout.decode("utf-8"))
        changed = normalized(text) != normalized(region["text"])
        lines.append({"region_id": region["id"], "polygon_px": region["polygon_px"],
            "crop_bounds_px": bounds, "first_pass_text": region["text"],
            "second_pass_text": text, "second_pass_confidence_0_100": score,
            "engines_disagree": changed,
            "needs_review": changed or score is None or score < 80,
            "selected_text": None, "human_approved": False})
    return {"schema": VERSION, "source_ocr": task["source"], "source_ocr_sha256": task["source_sha"],
        "source_asset_sha256": original["sha256"], "page_ids": json.loads(task["page_ids"]),
        "edition_language": "vi", "original_language": None, "created_at": now(),
        "config_signature": config["signature"], "lines": lines,
        "review_needed": any(line["needs_review"] for line in lines) or not lines,
        "state": "second_opinion_draft", "human_approved": False,
        "warning": "Engine agreement/scores do not prove correct spelling or meaning."}


def discover(base, database, root, signature):
    rows = base.execute("""SELECT j.id,j.output,j.asset,group_concat(p.page_id) AS page_ids
        FROM jobs j JOIN pages p ON p.job=j.id JOIN chapters c ON c.id=p.chapter
        WHERE j.status='complete' AND c.language='vi' GROUP BY j.id ORDER BY min(j.priority)""").fetchall()
    known = {(row[0], row[1]) for row in database.execute("SELECT source,source_stamp FROM jobs")}
    for row in rows:
        path = inside(root / "processing", row["output"])
        stat = path.stat()
        stamp = f"{stat.st_mtime_ns}:{stat.st_size}"
        if (row["output"], stamp) in known:
            continue
        raw = path.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        key = digest([signature, sha])
        asset = str(Path(row["asset"]).resolve().relative_to(root.resolve()))
        database.execute("INSERT OR IGNORE INTO jobs(id,source,source_sha,asset,page_ids,source_stamp,status) "
            "VALUES(?,?,?,?,?,?,'pending')", (key, row["output"], sha, asset,
                encoded(row["page_ids"].split(",")).decode(), stamp))
    database.commit()


def run(args):
    global STOP
    root = args.root.resolve()
    processing = root / "processing"
    if not (processing / "state.sqlite3").is_file():
        raise ValueError("first-pass processing DB missing; verify data disk mount")
    output = processing / "vietnamese"
    output.mkdir(exist_ok=True)
    with (output / "processor.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        config = {"schema": VERSION, "root": str(root), "tesseract": str(args.tesseract.resolve()),
            "tessdata": str(args.tessdata.resolve()), "library_dir": str(args.library_dir.resolve()) if args.library_dir else None,
            "binary_sha256": hashlib.sha256(args.tesseract.read_bytes()).hexdigest(),
            "model_sha256": hashlib.sha256((args.tessdata / "vie.traineddata").read_bytes()).hexdigest(),
            "padding_source_pixels": 3, "scale": 2, "border": 12, "psm": 7}
        config["signature"] = digest(config)
        old = output / "config.json"
        if old.exists() and json.loads(old.read_text())["signature"] != config["signature"]:
            raise ValueError("refinement config changed; preserve old output in a separate directory first")
        budget = Budget(output, args.reserve_gib * 1024**3, args.max_output_gib * 1024**3)
        budget.write(old, config)
        database = sqlite3.connect(output / "state.sqlite3")
        database.row_factory = sqlite3.Row
        database.execute("""CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, source TEXT,
            source_sha TEXT, asset TEXT, page_ids TEXT, source_stamp TEXT, status TEXT,
            output TEXT, error TEXT, UNIQUE(source,source_sha))""")
        database.execute("UPDATE jobs SET status='pending' WHERE status='running'")
        if args.retry_failed:
            database.execute("UPDATE jobs SET status='pending' WHERE status='failed'")
        for row in database.execute("SELECT id,output FROM jobs WHERE status='complete'").fetchall():
            if not (output / row["output"]).is_file():
                database.execute("UPDATE jobs SET status='pending' WHERE id=?", (row["id"],))
        database.commit()
        base = sqlite3.connect(f"file:{processing / 'state.sqlite3'}?mode=ro", uri=True)
        base.row_factory = sqlite3.Row
        def stop(signum, frame):
            global STOP
            STOP = True
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        active = {}
        processed = 0
        started = now()
        last_scan = last_status = 0
        state, reason = "running", None
        def status():
            atomic_json(output / "status.json", {"pid": os.getpid(), "state": state, "workers": args.workers,
                "started_at": started, "updated_at": now(), "processed_this_run": processed,
                "jobs": dict(database.execute("SELECT status,count(*) FROM jobs GROUP BY status").fetchall()),
                "stop_reason": reason})
        try:
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                while not STOP:
                    budget.check()
                    tick = time.monotonic()
                    if tick - last_scan >= 60:
                        discover(base, database, root, config["signature"])
                        last_scan = tick
                    if tick - last_status >= 10:
                        status()
                        last_status = tick
                    slots = args.workers - len(active)
                    if args.limit:
                        slots = min(slots, args.limit - processed - len(active))
                    for row in database.execute("SELECT * FROM jobs WHERE status='pending' ORDER BY rowid LIMIT ?", (slots,)).fetchall():
                        active[pool.submit(refine, dict(row), config)] = row["id"]
                        database.execute("UPDATE jobs SET status='running' WHERE id=?", (row["id"],))
                    database.commit()
                    if not active:
                        if not args.watch or args.limit and processed >= args.limit:
                            break
                        time.sleep(2)
                        continue
                    done, _ = wait(active, timeout=1, return_when=FIRST_COMPLETED)
                    for future in done:
                        key = active.pop(future)
                        try:
                            value = future.result()
                        except Exception as error:
                            database.execute("UPDATE jobs SET status='failed',error=? WHERE id=?", (str(error)[:1000], key))
                        else:
                            path = f"results/{key[:2]}/{key}.json"
                            budget.write(output / path, value)
                            database.execute("UPDATE jobs SET status='complete',output=?,error=NULL WHERE id=?", (path, key))
                        processed += 1
                        database.commit()
        except (RuntimeError, OSError, ValueError, sqlite3.Error) as error:
            state, reason = "stopped", str(error)
        finally:
            database.execute("UPDATE jobs SET status='pending' WHERE status='running'")
            database.commit()
            if state == "running":
                state = "stopped" if STOP else "batch_complete"
            status()
            base.close()
            database.close()
        print(json.dumps({"state": state, "processed": processed, "reason": reason}))
        if reason:
            raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--tesseract", type=Path, required=True)
    parser.add_argument("--tessdata", type=Path, required=True)
    parser.add_argument("--library-dir", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--retry-failed", action="store_true")
    parser.add_argument("--reserve-gib", type=float, default=20)
    parser.add_argument("--max-output-gib", type=float, default=2)
    args = parser.parse_args()
    if not 1 <= args.workers <= 8 or args.limit < 0 or args.reserve_gib < 0 or args.max_output_gib <= 0:
        parser.error("invalid workers/limit/storage budgets")
    run(args)


if __name__ == "__main__":
    main()
