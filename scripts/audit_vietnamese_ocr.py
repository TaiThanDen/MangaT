#!/usr/bin/env python3
"""Flag unchecked text alongside Vietnamese OCR corrections for image review."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata

from process_mangadex import atomic_json, now

WORD = re.compile(r"[^\W\d_]+", re.UNICODE)


def words(text):
    return WORD.findall(unicodedata.normalize("NFC", text).casefold())


def source_digest(second, suggestion):
    data = json.dumps([second, suggestion], ensure_ascii=False).encode()
    return hashlib.sha256(data).hexdigest()


def letter_base(word):
    return "".join(char for char in unicodedata.normalize("NFD", word)
                   if not unicodedata.combining(char))


def inspect(row, triage):
    first = words(row["first_text"])
    second = words(row["second_text"])
    suggested = words(row["suggested_text"])
    flags = []
    positions = []
    if len(first) != len(second) or len(second) != len(suggested):
        flags.append("source_token_counts_differ")
    unchanged = [
        index for index, (before, after) in enumerate(zip(second, suggested))
        if before == after
    ] if len(second) == len(suggested) else []
    issues = {}
    if len(first) == len(second):
        for index in unchanged:
            if first[index] != second[index]:
                issues[index] = {"index": index, "first": first[index], "second": second[index]}
    if issues:
        flags.append("unchanged_token_engine_disagreement")
    if len(second) == len(suggested):
        for index, (before, after) in enumerate(zip(second, suggested)):
            if before == after or ("đ" not in before and "đ" not in after):
                continue
            old_base, new_base = letter_base(before), letter_base(after)
            if len(old_base) == len(new_base) and any({old, new} == {"d", "đ"}
                                                     for old, new in zip(old_base, new_base)):
                issues[index] = {"index": index, "second": before, "suggested": after, "d_letter_change": True}
    if any(position.get("d_letter_change") for position in issues.values()):
        flags.append("changed_d_letter_needs_visual_review")
    if triage is None:
        flags.append("image_triage_pending")
    elif triage[0] != source_digest(row["second_text"], row["suggested_text"]):
        flags.append("image_triage_stale")
    else:
        readings = [words(text) for text in json.loads(triage[2] or "[]")]
        aligned = [reading for reading in readings if reading and len(reading) == len(second)]
        for index, issue in issues.items():
            if issue.get("d_letter_change"):
                issue["image_readings"] = [reading[index] for reading in aligned]
        image_disagreement = False
        for index in unchanged:
            observed = [reading[index] for reading in aligned]
            mismatch = any(token != second[index] for token in observed)
            if mismatch or (index in issues and observed):
                position = issues.setdefault(index, {"index": index, "second": second[index]})
                position["image_readings"] = observed
            image_disagreement |= mismatch
        if image_disagreement:
            flags.append("unchanged_token_image_disagreement")
        if unchanged and not aligned:
            flags.append("unchanged_tokens_lack_aligned_image_ocr")
    positions = [issues[index] for index in sorted(issues)]
    return flags, positions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repair-root", type=Path, required=True)
    parser.add_argument("--triage-db", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == args.repair_root.resolve() or output == args.triage_db.resolve().parent:
        parser.error("output must be a separate directory")
    output.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(args.triage_db.resolve().as_uri() + "?mode=ro", uri=True)
    triage = {(out, region): (digest, verdict, readings)
              for out, region, digest, verdict, readings in db.execute(
                  "SELECT output,region_id,source_digest,verdict,readings FROM lines")}
    db.close()
    counts = Counter()
    temp = output / "review.jsonl.tmp"
    with (args.repair_root / "review" / "corrections.jsonl").open(encoding="utf-8") as source, temp.open("w", encoding="utf-8") as dest:
        for raw in source:
            row = json.loads(raw)
            flags, positions = inspect(row, triage.get((row["output"], row["region_id"])))
            counts["lines"] += 1
            counts.update(flags)
            if flags:
                counts["flagged_lines"] += 1
                item = {"output": row["output"], "region_id": row["region_id"],
                        "source_digest": source_digest(row["second_text"], row["suggested_text"]),
                        "first_text": row["first_text"], "second_text": row["second_text"],
                        "suggested_text": row["suggested_text"], "flags": flags,
                        "positions": positions, "selected_text": None, "human_approved": False}
                dest.write(json.dumps(item, ensure_ascii=False) + "\n")
    temp.replace(output / "review.jsonl")
    atomic_json(output / "status.json", {"schema": "vi-ocr-audit-1", "updated_at": now(),
                                        "counts": dict(counts), "human_approved": False})
    print(json.dumps(dict(counts), ensure_ascii=False))


if __name__ == "__main__":
    main()
