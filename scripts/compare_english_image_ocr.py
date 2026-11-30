#!/usr/bin/env python3
"""Compare changed English OCR tokens with independent image OCR evidence."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import unicodedata

from process_mangadex import atomic_json, now
from repair_english_ocr import normalize as normalize_word, same_case

WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
DIGIT_GLYPHS = {"0": "od", "1": "ilt", "2": "z", "3": "e", "4": "y", "5": "s",
                "6": "g", "7": "lt", "8": "b", "9": "g"}


def words(text):
    return [unicodedata.normalize("NFKC", match.group()).casefold().replace("’", "'")
            for match in WORD.finditer(text)]


def compare(original, proposed, image):
    before, after, observed = words(original), words(proposed), words(image)
    if not before or len(before) != len(after) or len(after) != len(observed):
        return [], "unclear_alignment"
    changes = []
    for index, (old, new) in enumerate(zip(before, after)):
        seen = observed[index]
        if old == new:
            if seen == old:
                continue
            verdict = "unchanged_token_image_disagreement"
        else:
            verdict = "original" if seen == old else "proposal" if seen == new else "unclear"
        changes.append({"index": index, "original": old, "proposed": new,
                        "image_ocr": seen, "verdict": verdict})
    return changes, "compared" if before != after else "no_token_changes"


def mixed_glyph_draft(original, positions, lexicon):
    if not positions:
        return None
    replacements = []
    spans = list(WORD.finditer(original))
    for position in positions:
        before, after = position["original"], position["image_ocr"]
        if (not before.isascii() or not before.isalnum() or before.isalpha() or before.isdigit()
                or not after.isascii() or not after.isalpha() or len(before) != len(after)
                or len(after) < 3 or after not in lexicon
                or any(old != new and new not in DIGIT_GLYPHS.get(old, "") for old, new in zip(before, after))):
            return None
        span = spans[position["index"]]
        replacements.append((span.start(), span.end(), same_case(span.group(), after)))
    text = original
    for start, end, replacement in reversed(replacements):
        text = text[:start] + replacement + text[end:]
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews", type=Path, required=True)
    parser.add_argument("--image-ocr", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-unproposed", action="store_true",
                        help="compare image OCR with the original when there is no spelling proposal")
    parser.add_argument("--mixed-glyph-wordlist", type=Path, action="append", default=[],
                        help="propose image-supported digit-to-letter changes for review")
    args = parser.parse_args()
    if args.mixed_glyph_wordlist and not args.include_unproposed:
        parser.error("--mixed-glyph-wordlist requires --include-unproposed")
    lexicon = set()
    for path in args.mixed_glyph_wordlist:
        with path.open(encoding="utf-8") as stream:
            lexicon.update(normalize_word(line.strip()) for line in stream if line.strip())
    images = {}
    with args.image_ocr.open(encoding="utf-8") as stream:
        for raw in stream:
            row = json.loads(raw)
            key = (row["job_id"], row["region_id"])
            if key in images:
                raise ValueError(f"duplicate image OCR: {key}")
            images[key] = row
    args.output.mkdir(parents=True, exist_ok=True)
    temp = args.output / "review.jsonl.tmp"
    counts = Counter()
    with args.reviews.open(encoding="utf-8") as source, temp.open("w", encoding="utf-8") as dest:
        for raw in source:
            row = json.loads(raw)
            if row.get("suggested_text") is None and not args.include_unproposed:
                continue
            key = (row["job_id"], row["region_id"])
            image = images.get(key)
            state = "missing_image_ocr"
            positions = []
            if image:
                if (image["source_ocr_sha256"] != row["source_ocr_sha256"]
                        or image["asset_sha256"] != row["asset_sha256"]
                        or image["original_text"] != row["original_text"]
                        or image["suggested_text"] != row["suggested_text"]):
                    state = "stale_image_ocr"
                elif image["state"] != "read":
                    state = image["state"]
                else:
                    proposed = row["suggested_text"] if row["suggested_text"] is not None else row["original_text"]
                    positions, state = compare(row["original_text"], proposed,
                                               image["image_ocr_text"])
                    if row["suggested_text"] is None and state == "no_token_changes":
                        state = "checked_without_proposal"
            counts[state] += 1
            counts.update(position["verdict"] for position in positions)
            item = {"job_id": key[0], "region_id": key[1], "state": state,
                    "source_ocr_sha256": row["source_ocr_sha256"],
                    "asset_sha256": row["asset_sha256"], "original_text": row["original_text"],
                    "suggested_text": row["suggested_text"], "positions": positions,
                    "image_ocr_text": image.get("image_ocr_text") if image else None,
                    "human_approved": False, "selected_text": None}
            if lexicon and state == "checked_without_proposal":
                draft = mixed_glyph_draft(row["original_text"], positions, lexicon)
                if draft is not None:
                    item["review_draft_text"] = draft
                    item["review_draft_evidence"] = "image_ocr_mixed_glyphs"
                    counts["mixed_glyph_review_drafts"] += 1
            dest.write(json.dumps(item, ensure_ascii=False) + "\n")
    temp.replace(args.output / "review.jsonl")
    result = {"schema": "en-ocr-position-audit-1", "updated_at": now(),
              "counts": dict(counts), "human_approved": False}
    atomic_json(args.output / "status.json", result)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
