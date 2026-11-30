#!/usr/bin/env python3
"""Reread questionable Japanese regions with a tight perspective crop."""
import argparse
from collections import Counter
import hashlib
import io
import json
import math
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageOps
from audit_japanese_ocr import normalized
from process_mangadex import atomic_json, inside, now


def crop_polygon(image, points):
    if len(points) != 4 or any(len(point) != 2 for point in points):
        raise ValueError("expected four polygon corners")
    ul, ur, lr, ll = points
    if not all(math.isfinite(value) for corner in points for value in corner):
        raise ValueError("invalid polygon coordinates")
    width = max(math.dist(ul, ur), math.dist(ll, lr))
    height = max(math.dist(ul, ll), math.dist(ur, lr))
    if min(width, height) < 2:
        raise ValueError("degenerate polygon")
    # Preserve the detector's corner order and the original writing orientation.
    scale = min(2.0, 1024 / max(width, height))
    quad = [coordinate for corner in (ul, ll, lr, ur) for coordinate in corner]
    crop = image.transform((max(1, round(width * scale)), max(1, round(height * scale))),
                           Image.Transform.QUAD, quad, Image.Resampling.BICUBIC, fillcolor="white")
    return ImageOps.expand(crop, border=8, fill="white")


def reread(row, source, reader):
    raw = inside(source, row["source_ocr"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != row["source_sha256"]:
        raise ValueError("source OCR digest mismatch")
    record = json.loads(raw)
    line = next(item for item in record["lines"] if item["region_id"] == row["region_id"])
    if record["asset_sha256"] != row["asset_sha256"] or line["polygon_px"] != row["polygon_px"]:
        raise ValueError("source region evidence mismatch")
    image_bytes = Path(record["asset"]).read_bytes()
    if hashlib.sha256(image_bytes).hexdigest() != record["asset_sha256"]:
        raise ValueError("asset digest mismatch")
    with Image.open(io.BytesIO(image_bytes)) as image:
        if image.width * image.height > 80_000_000:
            raise ValueError("source image exceeds 80 megapixels")
        text, evidence = reader(crop_polygon(image.convert("RGB"), line["polygon_px"]))
    match = [key for key in ("first_pass_text", "second_opinion_text")
             if text and normalized(text) == normalized(line[key])]
    return {"state": "read" if text else "empty_reading", "polygon_ocr_text": text,
            "matches": match, **evidence}


def model_hash(path):
    with path.open("rb") as weights:
        return hashlib.file_digest(weights, "sha256").hexdigest()


def manga_reader(model_path):
    model_sha = model_hash(model_path / "pytorch_model.bin")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch
    from manga_ocr import MangaOcr
    torch.set_num_threads(1)
    model = MangaOcr(str(model_path), force_cpu=True)

    def read(crop):
        return model(crop), {"model_sha256": model_sha}

    return read, {"manga_ocr": model_sha}


def tesseract_reader(tessdata, executable):
    hashes = {language: model_hash(tessdata / f"{language}.traineddata")
              for language in ("jpn", "jpn_vert")}
    env = dict(os.environ, OMP_THREAD_LIMIT="1", TESSDATA_PREFIX=str(tessdata))

    def read(crop):
        language, mode = ("jpn_vert", "5") if crop.height > crop.width * 1.5 else ("jpn", "7")
        image = io.BytesIO()
        crop.save(image, format="PNG")
        result = subprocess.run([str(executable), "stdin", "stdout", "-l", language, "--oem", "1", "--psm", mode],
                                input=image.getvalue(), capture_output=True, env=env, timeout=60, check=True)
        return result.stdout.decode("utf-8").strip(), {
            "model_sha256": hashes[language], "model_language": language, "page_segmentation_mode": int(mode)}

    return read, hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--double-root", type=Path, required=True)
    parser.add_argument("--reviews", type=Path, required=True)
    backend = parser.add_mutually_exclusive_group(required=True)
    backend.add_argument("--model", type=Path)
    backend.add_argument("--tessdata", type=Path)
    parser.add_argument("--tesseract", type=Path, default=Path("/usr/bin/tesseract"))
    parser.add_argument("--review-flag", action="append", default=[],
                        help="select rows with any requested flag; defaults to potential neighbor contamination")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    if args.limit < 0 or args.output.resolve().is_relative_to(args.double_root.resolve()):
        parser.error("limit must be nonnegative and output must be outside source")
    if args.tessdata:
        engine = "tesseract"
        reader, hashes = tesseract_reader(args.tessdata, args.tesseract)
    else:
        engine = "manga_ocr"
        reader, hashes = manga_reader(args.model)
    flags = set(args.review_flag or ["second_reading_may_include_neighbors"])
    args.output.mkdir(parents=True, exist_ok=True)
    temporary = args.output / "review.jsonl.tmp"
    counts = Counter()
    with args.reviews.open(encoding="utf-8") as source, temporary.open("w", encoding="utf-8") as dest:
        for raw in source:
            row = json.loads(raw)
            if "region_id" not in row or flags.isdisjoint(row.get("flags", ())):
                continue
            try:
                result = reread(row, args.double_root.resolve(), reader)
            except (OSError, ValueError, KeyError, StopIteration, subprocess.SubprocessError) as exc:
                result = {"state": "error", "error": str(exc)[:500], "model_sha256": hashes.get(engine)}
            counts[result["state"]] += 1
            counts.update(result.get("matches", ()))
            dest.write(json.dumps({**row, **result, "human_approved": False,
                                   "selected_text": None, "engine": engine},
                                  ensure_ascii=False) + "\n")
            if args.limit and sum(counts[state] for state in ("read", "empty_reading", "error")) >= args.limit:
                break
    temporary.replace(args.output / "review.jsonl")
    status = {"schema": "ja-polygon-ocr-1", "counts": dict(counts), "limit": args.limit,
              "engine": engine, "model_hashes": hashes, "review_flags": sorted(flags),
              "updated_at": now(), "human_approved": False}
    atomic_json(args.output / "status.json", status)
    print(json.dumps(status))


if __name__ == "__main__":
    main()
