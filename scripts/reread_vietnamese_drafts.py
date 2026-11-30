#!/usr/bin/env python3
"""Read reconciled Vietnamese drafts with a separate crop and OCR pass."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import fcntl
import hashlib
import io
from itertools import islice
import json
import os
from pathlib import Path
import re
import subprocess
import unicodedata

from PIL import Image

from audit_vietnamese_ocr import source_digest
from process_mangadex import atomic_json, inside, now
from refine_vietnamese_ocr import crop_line

TOKEN = re.compile(r"[^\W_]+")


def tokens(text):
    return TOKEN.findall(unicodedata.normalize("NFC", text).casefold())


def compare(draft, reading):
    before, after = tokens(draft), tokens(reading)
    if not after:
        return "empty_reading", []
    if len(before) != len(after):
        return "token_count_differs", []
    differences = [
        {"index": i, "draft": old, "image_ocr": new}
        for i, (old, new) in enumerate(zip(before, after)) if old != new
    ]
    return ("token_disagreement" if differences else "tokens_agree"), differences


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def reread_page(task, args, env):
    relative, rows = task
    readings = []
    try:
        source = inside(args.double_root, relative).read_bytes()
        record = json.loads(source)
        if record["edition_language"] != "vi":
            raise ValueError("unexpected source language")
        asset = Path(record["asset"]).read_bytes()
        if sha256(asset) != record["asset_sha256"]:
            raise ValueError("asset hash mismatch")
        with Image.open(io.BytesIO(asset)) as image:
            if image.width * image.height > 80_000_000:
                raise ValueError("source image exceeds 80 megapixels")
            page = image.convert("RGB")
        regions = {row["region_id"]: row for row in record["lines"]}
    except (OSError, ValueError, KeyError) as exc:
        return [dict(row, state="source_error", error=str(exc)[:300]) for row in rows]
    source_sha = sha256(source)
    for row in rows:
        item = dict(row, source_ocr_sha256=source_sha, asset_sha256=record["asset_sha256"])
        try:
            region = regions[row["region_id"]]
            if region["second_opinion_text"] != row["second_text"]:
                raise ValueError("draft source text differs from the OCR record")
            crop, bounds = crop_line(page, region["polygon_px"])
            buffer = io.BytesIO()
            crop.save(buffer, format="PNG")
            result = subprocess.run(
                [str(args.tesseract), "stdin", "stdout", "-l", "vie", "--psm", "7"],
                input=buffer.getvalue(), capture_output=True, env=env, timeout=60, check=True,
            )
            text = result.stdout.decode("utf-8").strip()
            state, differences = compare(row["final_text"], text)
            item.update(state=state, image_ocr_text=text, positions=differences, crop_bounds_px=bounds)
        except (OSError, KeyError, ValueError, subprocess.SubprocessError) as exc:
            item.update(state="region_error", error=str(exc)[:300])
        readings.append(item)
    return readings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drafts", type=Path, required=True)
    parser.add_argument("--double-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tessdata", type=Path, required=True)
    parser.add_argument("--tesseract", type=Path, default=Path("/usr/bin/tesseract"))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    args.double_root = args.double_root.resolve()
    args.output = args.output.resolve()
    if (args.workers < 1 or args.workers > 8 or args.limit < 0
            or args.output.is_relative_to(args.double_root)
            or args.drafts.resolve().is_relative_to(args.output)):
        parser.error("output must be separate from inputs; workers must be 1–8 and limit nonnegative")
    with (args.tessdata / "vie.traineddata").open("rb") as model:
        model_sha = hashlib.file_digest(model, "sha256").hexdigest()
    env = dict(os.environ, TESSDATA_PREFIX=str(args.tessdata), OMP_THREAD_LIMIT="1")
    grouped = defaultdict(list)
    seen = set()
    raw_drafts = args.drafts.read_bytes()
    for raw in raw_drafts.splitlines():
        row = json.loads(raw)
        identity = row["output"], row["region_id"]
        if identity in seen or row["human_approved"] is not False:
            raise ValueError(f"invalid or duplicate unapproved draft: {identity}")
        seen.add(identity)
        grouped[row["output"]].append({
            "output": row["output"], "region_id": row["region_id"],
            "second_text": row["second_text"], "final_text": row["final_text"],
            "source_digest": source_digest(row["second_text"], row["suggested_text"]),
            "human_approved": False,
        })
        if args.limit and len(seen) >= args.limit:
            break
    args.output.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    status = {"schema": "vi-draft-image-reread-1", "drafts_sha256": sha256(raw_drafts),
              "model_sha256": model_sha, "expected": len(seen), "human_approved": False}

    def save_status(state):
        atomic_json(args.output / "status.json", dict(
            status, state=state, counts=dict(counts), updated_at=now()))

    with (args.output / "worker.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (args.output / "readings.jsonl").exists():
            raise ValueError("output already contains a completed reread")
        pending = args.output / "readings.jsonl.tmp"
        save_status("running")
        # Bounded submission prevents a slow page from retaining decoded pages in memory.
        group_iter = iter(grouped.items())
        with pending.open("w", encoding="utf-8") as dest, ThreadPoolExecutor(args.workers) as pool:
            while chunk := list(islice(group_iter, 250)):
                for readings in pool.map(lambda task: reread_page(task, args, env), chunk):
                    for item in readings:
                        dest.write(json.dumps(item, ensure_ascii=False) + "\n")
                        counts[item["state"]] += 1
                dest.flush()
                save_status("running")
        if sum(counts.values()) != len(seen):
            raise ValueError("reread did not cover every requested draft")
        pending.replace(args.output / "readings.jsonl")
        save_status("complete")
    print(json.dumps(dict(counts), ensure_ascii=False))


if __name__ == "__main__":
    main()
