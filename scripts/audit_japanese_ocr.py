#!/usr/bin/env python3
"""Create an evidence-linked review queue for Japanese OCR disagreements."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3
import unicodedata

from process_mangadex import atomic_json, inside, now


def normalized(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


IMAGE_ISSUES = {"clipped_region", "mixed_columns", "overlaid_text"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--double-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--image-reviews", type=Path, action="append", default=[])
    parser.add_argument("--polygon-readings", type=Path)
    parser.add_argument("--tesseract-readings", type=Path)
    args = parser.parse_args()
    source = args.double_root.resolve()
    target = args.output.resolve()
    if target == source or target.is_relative_to(source):
        parser.error("output must be outside the source directory")
    target.mkdir(parents=True, exist_ok=True)
    image_reviews = {}
    for path in args.image_reviews:
        with path.open(encoding="utf-8") as stream:
            for raw in stream:
                row = json.loads(raw)
                identity = row["source_ocr"], row["source_ocr_sha256"], row["region_id"]
                if identity in image_reviews:
                    raise ValueError(f"duplicate image review: {identity}")
                text, issue = row.get("agent_image_text"), row.get("issue")
                has_reading = isinstance(text, str) and bool(text.strip()) and issue is None
                has_issue = text is None and isinstance(issue, str) and issue in IMAGE_ISSUES
                if row["human_approved"] is not False or not (has_reading or has_issue):
                    raise ValueError(f"invalid agent image review: {identity}")
                image_reviews[identity] = row
    rereads = {}
    for name, path in (("polygon_ocr", args.polygon_readings), ("tesseract_ocr", args.tesseract_readings)):
        if path is None:
            continue
        readings = {}
        with path.open(encoding="utf-8") as stream:
            for raw in stream:
                row = json.loads(raw)
                identity = row["source_ocr"], row["source_sha256"], row["region_id"]
                expected_engine = "tesseract" if name == "tesseract_ocr" else "manga_ocr"
                if (identity in readings or row["human_approved"] is not False
                        or row.get("engine", "manga_ocr") != expected_engine):
                    raise ValueError(f"invalid or duplicate {name} reading: {identity}")
                readings[identity] = row
        rereads[name] = readings
    db = sqlite3.connect((source / "state.sqlite3").as_uri() + "?mode=ro", uri=True)
    jobs = db.execute("SELECT id,status,output,error FROM jobs WHERE language='ja' ORDER BY id").fetchall()
    db.close()
    queue = target / "review.jsonl"
    temporary = target / "review.jsonl.tmp"
    counts = Counter()
    with temporary.open("w", encoding="utf-8") as stream:
        for job, status, relative, error in jobs:
            if status != "complete" or not relative:
                counts[status] += 1
                stream.write(json.dumps({"job_id": job, "state": status, "error": error,
                                         "human_approved": False}, ensure_ascii=False) + "\n")
                continue
            try:
                raw = inside(source, relative).read_bytes()
                record = json.loads(raw)
                if record["edition_language"] != "ja" or record["schema"] != "double-check-1":
                    raise ValueError("unexpected source schema or language")
                record_sha = hashlib.sha256(raw).hexdigest()
                counts["pages"] += 1
                if not record["lines"]:
                    counts["empty_pages"] += 1
                    stream.write(json.dumps({"job_id": job, "source_ocr": relative,
                                             "source_sha256": record_sha, "flags": ["no_lines"],
                                             "human_approved": False}, ensure_ascii=False) + "\n")
                for line in record["lines"]:
                    first, second = line["first_pass_text"], line["second_opinion_text"]
                    polygon = line["polygon_px"]
                    xs, ys = zip(*polygon)
                    width, height = max(xs) - min(xs), max(ys) - min(ys)
                    flags = []
                    if normalized(first) != normalized(second):
                        flags.append("engines_disagree")
                    if not normalized(first) or not normalized(second):
                        flags.append("empty_reading")
                    if width > height * 2:
                        flags.append("horizontal_region_check_reading_order")
                    if line.get("crop_method") == "bounded_polygon_oversized_region":
                        flags.append("oversized_region_check_geometry")
                    if len(normalized(second)) >= 2 * max(len(normalized(first)), 1):
                        flags.append("second_reading_may_include_neighbors")
                    counts["lines"] += 1
                    if not flags:
                        flags.append("agreement_needs_image_review")
                    counts["review_lines"] += 1
                    counts.update(flags)
                    item = {"job_id": job, "source_ocr": relative, "source_sha256": record_sha,
                            "asset_sha256": record["asset_sha256"], "asset": record["asset"],
                            "region_id": line["region_id"], "polygon_px": polygon,
                            "first_pass_text": first, "second_opinion_text": second,
                            "flags": flags, "selected_text": None, "human_approved": False}
                    identity = relative, record_sha, line["region_id"]
                    image_review = image_reviews.pop(identity, None)
                    if image_review:
                        if image_review["asset_sha256"] != record["asset_sha256"]:
                            raise ValueError("image review asset hash mismatch")
                        if image_review.get("issue"):
                            item["agent_image_issue"] = image_review["issue"]
                            item["flags"].append("agent_image_issue_" + item["agent_image_issue"])
                            counts["agent_geometry_reviews"] += 1
                        else:
                            item["agent_image_text"] = image_review["agent_image_text"]
                            item["flags"].append("agent_image_reading")
                            counts["agent_image_reading"] += 1
                    for name, readings in rereads.items():
                        reading = readings.pop(identity, None)
                        if reading is None:
                            continue
                        if (reading["asset_sha256"] != item["asset_sha256"] or reading["polygon_px"] != polygon
                                or reading["first_pass_text"] != first or reading["second_opinion_text"] != second):
                            raise ValueError(f"{name} reading describes a different source region: {identity}")
                        evidence = {"state": reading["state"], "model_sha256": reading["model_sha256"],
                                    "text": reading.get("polygon_ocr_text"), "error": reading.get("error")}
                        if name == "tesseract_ocr":
                            evidence.update(model_language=reading.get("model_language"),
                                            page_segmentation_mode=reading.get("page_segmentation_mode"))
                        item[name] = evidence
                        counts[name + "_" + reading["state"]] += 1
                    stream.write(json.dumps(item, ensure_ascii=False) + "\n")
            except (OSError, ValueError, KeyError, TypeError) as exc:
                counts["errors"] += 1
                stream.write(json.dumps({"job_id": job, "state": "audit_error", "error": str(exc),
                                         "human_approved": False}, ensure_ascii=False) + "\n")
    if image_reviews:
        raise ValueError(f"{len(image_reviews)} image reviews did not match current OCR records")
    for name, readings in rereads.items():
        if readings:
            raise ValueError(f"{len(readings)} {name} readings did not match current OCR records")
    temporary.replace(queue)
    atomic_json(target / "status.json", {"schema": "ja-ocr-audit-1", "updated_at": now(),
                                        "counts": dict(counts), "human_approved": False})
    print(json.dumps(dict(counts), ensure_ascii=False))


if __name__ == "__main__":
    main()
