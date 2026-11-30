#!/usr/bin/env python3
"""Read English OCR proposal regions with a second local OCR engine."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import unicodedata

from PIL import Image, ImageOps
from process_mangadex import atomic_json, inside, now
from refine_vietnamese_ocr import crop_line
from repair_english_ocr import ASCII_WORD, WORD, normalize as normalize_word, without_diacritics


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def suspect_diacritics(text, lexicon):
    for token in WORD.findall(text):
        word = normalize_word(token)
        if word.isascii() or word in lexicon:
            continue
        plain = without_diacritics(word)
        if plain in lexicon and ASCII_WORD.fullmatch(plain):
            return True
    return False


def check(row, args):
    identity = {"job_id": row["job_id"], "region_id": row["region_id"],
                "source_ocr_sha256": row["source_ocr_sha256"],
                "asset_sha256": row["asset_sha256"],
                "original_text": row["original_text"], "suggested_text": row["suggested_text"],
                "human_approved": False, "selected_text": None}
    try:
        raw = inside(args.ocr_root, row["source_ocr"]).read_bytes()
        if sha(raw) != row["source_ocr_sha256"]:
            raise ValueError("source OCR hash mismatch")
        data = json.loads(raw)
        if data["sha256"] != row["asset_sha256"]:
            raise ValueError("source asset hash mismatch")
        original = next(x for x in data["regions"] if x["id"] == row["region_id"])
        if original["text"] != row["original_text"] or original["polygon_px"] != row["polygon_px"]:
            raise ValueError("region evidence mismatch")
        asset_dir = args.asset_root / row["asset_sha256"][:2]
        assets = [p for p in asset_dir.glob(row["asset_sha256"] + ".*") if p.is_file()]
        if len(assets) != 1:
            raise ValueError("asset missing or ambiguous")
        image_bytes = assets[0].read_bytes()
        if sha(image_bytes) != row["asset_sha256"]:
            raise ValueError("asset content hash mismatch")
        with Image.open(io.BytesIO(image_bytes)) as image:
            crop, bounds = crop_line(image.convert("RGB"), original["polygon_px"])
        env = dict(os.environ, OMP_THREAD_LIMIT="1", TESSDATA_PREFIX=str(args.tessdata))
        if args.library_dir:
            env["LD_LIBRARY_PATH"] = str(args.library_dir)
        grayscale = crop.convert("L")
        attempts = []
        for mode, variant, pixels in (
            ("7", "original", crop),
            ("13", "contrast", ImageOps.autocontrast(grayscale)),
        ):
            buffer = io.BytesIO()
            pixels.save(buffer, format="PNG")
            result = subprocess.run([str(args.tesseract), "stdin", "stdout", "-l", "eng", "--psm", mode],
                                    input=buffer.getvalue(), capture_output=True, env=env,
                                    timeout=120, check=True)
            text = result.stdout.decode("utf-8").strip()
            attempts.append({"psm": mode, "variant": variant, "text": text})
            if any(character.isalnum() for character in text):
                break
        read = any(character.isalnum() for character in text)
        comparison = "unclear"
        if row["suggested_text"] is not None and normalize(row["original_text"]) != normalize(row["suggested_text"]):
            if normalize(text) == normalize(row["original_text"]):
                comparison = "supports_original"
            elif normalize(text) == normalize(row["suggested_text"]):
                comparison = "supports_proposal"
        return {**identity, "state": "read" if read else "empty_reading",
                "image_ocr_text": text, "comparison": comparison, "crop_bounds_px": bounds,
                "attempts": attempts}
    except (OSError, ValueError, KeyError, StopIteration, subprocess.SubprocessError) as exc:
        return {**identity, "state": "error", "error": str(exc)[:500]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews", type=Path, required=True)
    parser.add_argument("--ocr-root", type=Path, required=True)
    parser.add_argument("--asset-root", type=Path, required=True)
    parser.add_argument("--tesseract", type=Path, required=True)
    parser.add_argument("--tessdata", type=Path, required=True)
    parser.add_argument("--library-dir", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--include-unproposed", action="store_true",
                        help="also reread rows that have no spelling proposal")
    parser.add_argument("--diacritic-wordlist", type=Path, action="append", default=[],
                        help="only reread lines where removing diacritics yields a known word; repeat for variants")
    parser.add_argument("--only-unproposed", action="store_true",
                        help="reread queued lines without a spelling proposal or agent image review")
    parser.add_argument("--review-flag", action="append", default=[],
                        help="reread rows with any of these existing review flags")
    args = parser.parse_args()
    if not 1 <= args.workers <= 8 or args.limit < 0:
        parser.error("workers must be 1..8 and limit must be nonnegative")
    if not (args.tessdata / "eng.traineddata").is_file():
        parser.error("eng.traineddata missing")
    if args.include_unproposed and args.only_unproposed:
        parser.error("choose either --include-unproposed or --only-unproposed")
    args.ocr_root = args.ocr_root.resolve()
    args.output = args.output.resolve()
    if args.output == args.ocr_root or args.output.is_relative_to(args.ocr_root):
        parser.error("output must be outside the OCR source directory")
    args.output.mkdir(parents=True, exist_ok=True)
    lexicon = set()
    for path in args.diacritic_wordlist:
        with path.open(encoding="utf-8") as stream:
            lexicon.update(normalize_word(line.strip()) for line in stream if line.strip())
    rows = []
    review_flags = set(args.review_flag)
    with args.reviews.open(encoding="utf-8") as stream:
        for raw in stream:
            row = json.loads(raw)
            proposed = row.get("suggested_text") is not None
            if args.only_unproposed:
                if proposed or "agent_image_review" in row["review_flags"]:
                    continue
            elif not proposed and not args.include_unproposed:
                continue
            if review_flags and review_flags.isdisjoint(row["review_flags"]):
                continue
            if args.diacritic_wordlist and not suspect_diacritics(row["original_text"], lexicon):
                continue
            rows.append(row)
            if args.limit and len(rows) >= args.limit:
                break
    if args.diacritic_wordlist or review_flags:
        selection = args.output / "input-selection.jsonl.tmp"
        with selection.open("w", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        selection.replace(args.output / "input-selection.jsonl")
    counts = Counter()
    temp = args.output / "review.jsonl.tmp"
    with temp.open("w", encoding="utf-8") as stream, ThreadPoolExecutor(max_workers=args.workers) as pool:
        for row in pool.map(lambda item: check(item, args), rows):
            counts[row["state"]] += 1
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    temp.replace(args.output / "review.jsonl")
    status = {"schema": "en-ocr-image-audit-1", "counts": dict(counts),
              "model_sha256": sha((args.tessdata / "eng.traineddata").read_bytes()),
              "updated_at": now(), "human_approved": False}
    if args.review_flag:
        status["review_flags"] = sorted(review_flags)
    atomic_json(args.output / "status.json", status)
    print(json.dumps(status))
    return int(bool(counts["error"]))


if __name__ == "__main__":
    raise SystemExit(main())
