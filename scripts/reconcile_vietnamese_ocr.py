#!/usr/bin/env python3
"""Combine Vietnamese correction triage with the unchecked-word audit."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from audit_vietnamese_ocr import source_digest, words
from process_mangadex import atomic_json, now


def key(row):
    return row["output"], row["region_id"]


def load_image_reviews(path, double_root):
    reviews = {}
    with path.open(encoding="utf-8") as stream:
        for raw in stream:
            row = json.loads(raw)
            identity = key(row)
            if identity in reviews:
                raise ValueError(f"duplicate image review: {identity}")
            if (row["evidence"] != "agent_visual_review" or row["human_approved"] is not False
                    or not row["agent_image_text"].strip()):
                raise ValueError(f"invalid agent image review: {identity}")
            source_path = (double_root / row["output"]).resolve()
            if not source_path.is_relative_to(double_root):
                raise ValueError(f"image review source outside double-check root: {identity}")
            source = source_path.read_bytes()
            record = json.loads(source)
            if (hashlib.sha256(source).hexdigest() != row["source_ocr_sha256"]
                    or record["asset_sha256"] != row["asset_sha256"]
                    or record["edition_language"] != "vi"
                    or not any(line["region_id"] == row["region_id"] for line in record["lines"])):
                raise ValueError(f"image review describes a different OCR source: {identity}")
            reviews[identity] = row
    return reviews


def load_draft_reread(root, drafts):
    status = json.loads((root / "status.json").read_text())
    with drafts.open("rb") as stream:
        drafts_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    if (status["schema"] != "vi-draft-image-reread-1" or status["state"] != "complete"
            or status["human_approved"] is not False
            or status["drafts_sha256"] != drafts_hash):
        raise ValueError("draft reread is incomplete or describes a different draft file")
    readings = {}
    counts = Counter()
    with (root / "readings.jsonl").open(encoding="utf-8") as stream:
        for raw in stream:
            row = json.loads(raw)
            identity = key(row)
            if identity in readings or row["human_approved"] is not False:
                raise ValueError(f"invalid or duplicate draft reread: {identity}")
            readings[identity] = row
            counts[row["state"]] += 1
    if len(readings) != status["expected"] or counts != status["counts"]:
        raise ValueError("draft reread status does not match its readings")
    seen = set()
    with drafts.open(encoding="utf-8") as stream:
        for raw in stream:
            draft = json.loads(raw)
            identity = key(draft)
            row = readings.get(identity)
            if (identity in seen or row is None or row["final_text"] != draft["final_text"]
                    or row["source_digest"] != source_digest(draft["second_text"], draft["suggested_text"])):
                raise ValueError(f"draft reread lacks matching evidence: {identity}")
            seen.add(identity)
    if len(seen) != len(readings):
        raise ValueError("draft reread contains unexpected records")
    return readings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--triage-root", type=Path, required=True)
    parser.add_argument("--audit-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--image-reviews", type=Path)
    parser.add_argument("--double-root", type=Path)
    parser.add_argument("--draft-reread", type=Path)
    parser.add_argument("--drafts", type=Path)
    parser.add_argument("--review-draft-word", action="append", default=[],
                        help="send otherwise retained drafts containing this audited word to visual review")
    args = parser.parse_args()
    if (args.image_reviews is None) != (args.double_root is None):
        parser.error("--image-reviews and --double-root must be supplied together")
    if (args.draft_reread is None) != (args.drafts is None):
        parser.error("--draft-reread and --drafts must be supplied together")
    suspect_words = set()
    for text in args.review_draft_word:
        tokens = words(text)
        if len(tokens) != 1:
            parser.error("--review-draft-word requires one word per argument")
        suspect_words.add(tokens[0])
    triage = args.triage_root.resolve()
    audit = args.audit_root.resolve()
    output = args.output.resolve()
    if output in (triage, audit) or output.is_relative_to(triage) or output.is_relative_to(audit):
        parser.error("output must be separate from both input directories")
    if args.drafts and (args.drafts.resolve().is_relative_to(output)
                        or output.is_relative_to(args.draft_reread.resolve())):
        parser.error("output must be separate from prior drafts and draft reread evidence")
    output.mkdir(parents=True, exist_ok=True)
    summary = json.loads((triage / "export.json").read_text())
    audit_summary = json.loads((audit / "status.json").read_text())
    audit_rows = {}
    with (audit / "review.jsonl").open(encoding="utf-8") as stream:
        for raw in stream:
            item = json.loads(raw)
            identity = key(item)
            if identity in audit_rows:
                raise ValueError(f"duplicate audit row: {identity}")
            audit_rows[identity] = item
    if len(audit_rows) != audit_summary["counts"]["flagged_lines"]:
        raise ValueError("audit row count does not match its status")
    if audit_summary["counts"]["lines"] != summary["triage_lines"]:
        raise ValueError("audit and triage have different source counts")
    image_reviews = load_image_reviews(args.image_reviews, args.double_root.resolve()) if args.image_reviews else {}
    rereads = load_draft_reread(args.draft_reread, args.drafts) if args.draft_reread else {}
    seen = set()
    counts = Counter()
    with (output / "final.jsonl.tmp").open("w", encoding="utf-8") as final, (output / "review.jsonl.tmp").open("w", encoding="utf-8") as review:
        for name in ("final", "review"):
            with (triage / f"{name}.jsonl").open(encoding="utf-8") as source:
                for raw in source:
                    row = json.loads(raw)
                    identity = key(row)
                    if identity in seen:
                        raise ValueError(f"duplicate triage row: {identity}")
                    seen.add(identity)
                    evidence = audit_rows.get(identity)
                    image_review = image_reviews.get(identity)
                    reread = rereads.get(identity)
                    if evidence or image_review or reread:
                        expected = source_digest(row["second_text"], row["suggested_text"])
                    if evidence:
                        if evidence["source_digest"] != expected:
                            raise ValueError(f"audit describes a different proposal: {identity}")
                        row["unchecked_word_audit"] = {
                            "flags": evidence["flags"], "positions": evidence["positions"]}
                    if image_review:
                        if image_review["source_digest"] != expected:
                            raise ValueError(f"image review describes a different proposal: {identity}")
                        row["agent_image_review"] = image_review
                        row["review_draft_text"] = image_review["agent_image_text"]
                        row["human_approved"] = False
                        counts["agent_image_reviews"] += 1
                    reread_needs_review = False
                    if reread:
                        if (reread["source_digest"] != expected or name != "final"
                                or reread["final_text"] != row["final_text"]):
                            raise ValueError(f"draft reread describes a different triage decision: {identity}")
                        counts["draft_reread_checked"] += 1
                        reread_needs_review = reread["state"] != "tokens_agree"
                        if reread_needs_review:
                            row["draft_image_reread"] = reread
                            counts["draft_reread_needs_review"] += 1
                    draft_words = []
                    if (suspect_words and name == "final" and not evidence and not image_review
                            and not reread_needs_review):
                        draft_words = sorted(suspect_words.intersection(words(row["final_text"])))
                        if draft_words:
                            row["draft_words_needing_visual_review"] = draft_words
                            counts["draft_word_needs_review"] += 1
                    if name == "review" or evidence or image_review or reread_needs_review or draft_words:
                        if name == "final":
                            row["previous_decision"] = row.pop("decision")
                            row["previous_final_text"] = row.pop("final_text")
                            if image_review:
                                row["decision"] = "needs_review_agent_image"
                            elif reread_needs_review:
                                row["decision"] = "needs_review_draft_image_reread"
                            elif draft_words:
                                row["decision"] = "needs_review_draft_word"
                            elif "changed_d_letter_needs_visual_review" in evidence["flags"]:
                                row["decision"] = "needs_review_d_letter"
                            else:
                                row["decision"] = "needs_review_unchecked_words"
                            counts["moved_to_review"] += 1
                        dest = review
                        counts["review"] += 1
                    else:
                        dest = final
                        counts["final"] += 1
                    dest.write(json.dumps(row, ensure_ascii=False) + "\n")
    if (len(seen) != summary["triage_lines"] or not seen.issuperset(audit_rows)
            or not seen.issuperset(image_reviews) or not seen.issuperset(rereads)):
        raise ValueError("audit and triage identifiers do not match")
    (output / "final.jsonl.tmp").replace(output / "final.jsonl")
    (output / "review.jsonl.tmp").replace(output / "review.jsonl")
    status = {"schema": "vi-ocr-reconciled-1", "triage_updated_at": summary["updated_at"],
              "audit_updated_at": audit_summary["updated_at"], "triage_state": summary["state"],
              "counts": dict(counts), "updated_at": now(), "human_approved": False}
    if args.draft_reread:
        status["draft_reread"] = json.loads((args.draft_reread / "status.json").read_text())
    if suspect_words:
        status["review_draft_words"] = sorted(suspect_words)
    atomic_json(output / "status.json", status)
    print(json.dumps(status, ensure_ascii=False))


if __name__ == "__main__":
    main()
