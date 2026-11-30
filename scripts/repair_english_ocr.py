#!/usr/bin/env python3
"""Propose English OCR text repairs from local lexical and phrase evidence."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import fcntl
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import signal
import sqlite3
import unicodedata
import zipfile

from process_mangadex import GIB, VERSION as OCR_VERSION, atomic_json, digest, encoded, inside, now

VERSION = "en-ocr-repair-1"
REPAIR_REVISION = 6
WORD = re.compile(r"(?<!\w)[^\W\d_]+(?:['’][^\W\d_]+)*(?!\w)")
ASCII_WORD = re.compile(r"[a-z]+(?:'[a-z]+)*")
IMAGE_REVIEW_ISSUES = {"clipped_text_region", "mixed_dialogue_regions", "non_text_region"}
CONFUSIONS = {
    "q": "og", "o": "q", "g": "q", "i": "l", "l": "i", "u": "v", "v": "u",
    "c": "e", "e": "c",
    "α": "a", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x",
}
STOP = False


def normalize(word):
    return unicodedata.normalize("NFC", word).lower().replace("’", "'")


def file_sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def neighbors(text, matches, index):
    match = matches[index]
    left = matches[index - 1] if index else None
    right = matches[index + 1] if index + 1 < len(matches) else None
    return (
        normalize(left[0]) if left and text[left.end():match.start()].isspace() else "",
        normalize(right[0]) if right and text[match.end():right.start()].isspace() else "",
    )


def load_context(archives):
    counts = Counter()
    seen = set()
    for path in archives:
        with zipfile.ZipFile(path) as archive:
            members = [name for name in archive.namelist() if name.endswith(".en")]
            if len(members) != 1:
                raise ValueError(f"{path.name}: expected one English .en member")
            with archive.open(members[0]) as raw, io.TextIOWrapper(raw, encoding="utf-8") as stream:
                for line in stream:
                    sentence = normalize(line.strip())
                    if not sentence or sentence in seen:
                        continue
                    seen.add(sentence)
                    words = list(WORD.finditer(sentence))
                    counts.update({
                        (left[0], right[0])
                        for left, right in zip(words, words[1:])
                        if sentence[left.end():right.start()].isspace()
                    })
    return counts


def without_diacritics(word):
    return "".join(part for part in unicodedata.normalize("NFD", word)
                   if not unicodedata.combining(part))


def candidate_words(word, lexicon):
    for index, char in enumerate(word):
        unmarked = without_diacritics(char)
        alternatives = CONFUSIONS.get(char, "")
        if unmarked != char and len(unmarked) == 1 and unmarked.isascii():
            alternatives += unmarked
        for alternative in alternatives:
            candidate = word[:index] + alternative + word[index + 1:]
            if candidate in lexicon and ASCII_WORD.fullmatch(candidate):
                yield candidate


def same_case(original, word):
    if original.isupper():
        word = word.upper()
    elif original.istitle() or word == "i" or word.startswith("i'"):
        word = word.capitalize()
    return word.replace("'", "’") if "’" in original else word


def inspect_line(region, lexicon, context, image_review=None):
    text = region["text"]
    score = region.get("recognition_score")
    if image_review is not None:
        image_text = image_review.get("image_text")
        changed = image_text is not None and image_text != text
        review_flags = ["agent_image_review"]
        if image_text is None:
            review_flags.append(image_review["issue"])
        return {
            "region_id": region["id"], "original_text": text,
            "suggested_text": image_text if changed else None,
            "recognition_score": score, "polygon_px": region.get("polygon_px"),
            "review_flags": review_flags,
            "edits": [{"start": 0, "end": len(text), "original": text,
                       "suggested": image_text, "evidence": "agent_image_review"}] if changed else [],
            "human_approved": False, "selected_text": None,
        }
    flags = set()
    if score is not None and score < 0.85:
        flags.add("low_ocr_score")
    if not text.strip():
        flags.add("empty_text")
    if re.search(r"(?i)\b(?:ill|well|shell|were|its|id|im|ive|youre|theyre|dont|cant|wont)\b", text):
        flags.add("possible_missing_apostrophe")
    if re.search(r"(?i)(?:[a-z]\d|\d[a-z])", text):
        flags.add("mixed_letters_and_digits")
    if re.search(r"(?i)[a-z]/[a-z]", text):
        flags.add("slash_between_letters")
    edits = []
    matches = list(WORD.finditer(text))
    for index, match in enumerate(matches):
        original = match[0]
        word = normalize(original)
        if word in lexicon:
            continue
        # Hyphens can mark names, honorifics, and words continued on the next line.
        if ((match.end() < len(text) and text[match.end()] in "-‐‑")
                or (match.start() > 0 and text[match.start() - 1] in "-‐‑")):
            flags.add("split_word")
            continue
        candidates = set(candidate_words(word, lexicon))
        if candidates or len(word) >= 3 or not ASCII_WORD.fullmatch(word):
            flags.add("unrecognized_token")
        if not candidates:
            continue
        left, right = neighbors(text, matches, index)
        ranked = sorted(
            ((context[left, candidate] + context[candidate, right], candidate)
             for candidate in candidates),
            reverse=True,
        )
        support, winner = ranked[0]
        runner_up = ranked[1][0] if len(ranked) > 1 else 0
        # Reject mixed-case words such as brand names and weak or tied context.
        if support < 3 or support < 2 * runner_up or support == runner_up or not (
            original.isupper() or original.islower() or original.istitle()
        ):
            flags.add("weak_or_ambiguous_context")
            continue
        edits.append({
            "start": match.start(), "end": match.end(), "original": original,
            "suggested": same_case(original, winner), "context_hits": support,
            "competing_context_hits": runner_up,
        })
    suggestion = text
    for edit in reversed(edits):
        suggestion = suggestion[:edit["start"]] + edit["suggested"] + suggestion[edit["end"]:]
    if edits:
        flags.add("spelling_proposal")
    if flags:
        return {
            "region_id": region["id"], "original_text": text,
            "suggested_text": suggestion if edits else None,
            "recognition_score": score, "polygon_px": region.get("polygon_px"),
            "review_flags": sorted(flags), "edits": edits,
            "human_approved": False, "selected_text": None,
        }
    return None


def open_output(path, configuration):
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=DELETE")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS pages(
            job_id TEXT PRIMARY KEY, asset_sha256 TEXT NOT NULL, source_ocr TEXT NOT NULL,
            source_ocr_sha256 TEXT, line_count INTEGER NOT NULL, review_flags TEXT NOT NULL,
            error TEXT
        );
        CREATE TABLE IF NOT EXISTS reviews(
            job_id TEXT NOT NULL, region_id TEXT NOT NULL,
            suggested INTEGER NOT NULL, evidence TEXT NOT NULL,
            PRIMARY KEY(job_id, region_id)
        );
    """)
    stored = db.execute("SELECT value FROM settings WHERE key='configuration'").fetchone()
    current = encoded(configuration).decode()
    if stored and stored[0] != current:
        db.close()
        raise ValueError("output configuration changed; use a separate output directory")
    db.execute("INSERT OR IGNORE INTO settings VALUES ('configuration', ?)", (current,))
    db.commit()
    return db


def store_page(db, job, asset_hash, relative, source_hash, page, reviews, error):
    db.execute("DELETE FROM reviews WHERE job_id=?", (job,))
    db.execute(
        "INSERT OR REPLACE INTO pages VALUES (?, ?, ?, ?, ?, ?, ?)",
        (job, asset_hash, relative, source_hash,
         len(page.get("regions", [])) if error is None else 0,
         encoded(page.get("review_flags", []) if error is None else []).decode(), error),
    )
    db.executemany(
        "INSERT INTO reviews VALUES (?, ?, ?, ?)",
        [(job, row["region_id"], int(row["suggested_text"] is not None), encoded(row).decode())
         for row in reviews],
    )


def export_reviews(db, output, configuration):
    target = output / "review.jsonl"
    temporary = output / "review.jsonl.tmp"
    configuration_id = digest(configuration)
    rows = db.execute("""
        SELECT p.job_id,p.asset_sha256,p.source_ocr,p.source_ocr_sha256,r.evidence
        FROM reviews r JOIN pages p USING(job_id) ORDER BY r.job_id,r.region_id
    """)
    with temporary.open("wb") as stream:
        for job, asset, relative, source_hash, evidence in rows:
            stream.write(encoded({
                "schema": VERSION, "job_id": job, "edition_language": "en",
                "asset_sha256": asset, "source_ocr": relative, "source_ocr_sha256": source_hash,
                "configuration_id": configuration_id, **json.loads(evidence),
            }) + b"\n")
    temporary.replace(target)


def load_image_reviews(raw):
    reviews = {}
    for line in raw.splitlines():
        row = json.loads(line)
        key = row["source_ocr_sha256"], row["region_id"]
        text = row.get("image_text")
        issue = row.get("issue")
        valid_reading = isinstance(text, str) and bool(text.strip()) and issue is None
        valid_issue = text is None and isinstance(issue, str) and issue in IMAGE_REVIEW_ISSUES
        if key in reviews or not (valid_reading or valid_issue):
            raise ValueError(f"invalid or duplicate image review for {key}")
        reviews[key] = row
    return reviews


def run(args):
    source = args.source_db.resolve()
    root = (args.ocr_root or source.parent).resolve()
    output = args.output.resolve()
    if output == root or (output / "state.sqlite3").resolve() == source:
        raise ValueError("output must be separate from the first-pass processing ledger")
    output.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(output).free < args.reserve_gib * GIB:
        raise ValueError("free-space reserve reached")
    wordlists = [path.read_bytes() for path in args.wordlist]
    image_notes = args.image_reviews.read_bytes() if args.image_reviews else b""
    image_reviews = load_image_reviews(image_notes)
    config = {
        "schema": VERSION, "repair_revision": REPAIR_REVISION, "ocr_root": str(root),
        "wordlist_sha256": sorted(hashlib.sha256(words).hexdigest() for words in wordlists),
        "context_sha256": sorted(file_sha256(path) for path in args.context_zip),
        "image_reviews_sha256": hashlib.sha256(image_notes).hexdigest(),
    }
    lexicon = {
        normalize(word.strip())
        for words in wordlists
        for word in words.decode("utf-8").splitlines()
        if word.strip()
    }
    context = load_context(args.context_zip)
    with (output / "processor.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as with_source:
            jobs = with_source.execute("""
                SELECT DISTINCT j.id,j.sha,j.output FROM chapters c
                CROSS JOIN pages p ON p.chapter=c.id CROSS JOIN jobs j ON j.id=p.job
                WHERE c.language='en' AND j.route='latin' AND j.status='complete'
                AND j.output IS NOT NULL ORDER BY j.id
            """).fetchall()
        updated = reused = 0
        stop_reason = None
        with closing(open_output(output / "state.sqlite3", config)) as db:
            known = {job: (asset, relative, sha) for job, asset, relative, sha in db.execute(
                "SELECT job_id,asset_sha256,source_ocr,source_ocr_sha256 FROM pages WHERE error IS NULL"
            )}
            for job, asset, relative in jobs:
                if STOP or (args.limit and updated >= args.limit):
                    stop_reason = "signal" if STOP else "limit"
                    break
                if updated % 100 == 0 and shutil.disk_usage(output).free < args.reserve_gib * GIB:
                    stop_reason = "free-space reserve reached"
                    break
                page, reviews, source_hash, error = {}, [], None, None
                try:
                    raw = inside(root, relative).read_bytes()
                    source_hash = hashlib.sha256(raw).hexdigest()
                    if known.get(job) == (asset, relative, source_hash):
                        reused += 1
                        continue
                    page = json.loads(raw)
                    if (page["schema"], page["route"], page["sha256"]) != (OCR_VERSION, "latin", asset):
                        raise ValueError("source OCR schema, route or asset hash mismatch")
                    regions = page["regions"]
                    if len({region["id"] for region in regions}) != len(regions):
                        raise ValueError("duplicate source region ID")
                    reviews = []
                    for region in regions:
                        image_review = image_reviews.get((source_hash, region["id"]))
                        review = inspect_line(region, lexicon, context, image_review)
                        if review is not None:
                            reviews.append(review)
                except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
                    error = str(exc) or type(exc).__name__
                store_page(db, job, asset, relative, source_hash, page, reviews, error)
                updated += 1
                if updated % 100 == 0:
                    db.commit()
            db.commit()
            # Exclude jobs that are no longer complete in the supplied ledger.
            with db:
                active = {job for job, _, _ in jobs}
                stale = [(job,) for job, in db.execute("SELECT job_id FROM pages") if job not in active]
                db.executemany("DELETE FROM reviews WHERE job_id=?", stale)
                db.executemany("DELETE FROM pages WHERE job_id=?", stale)
            pages, errors, lines = db.execute(
                "SELECT count(*),count(error),coalesce(sum(line_count),0) FROM pages"
            ).fetchone()
            reviewed, proposed = db.execute(
                "SELECT count(*),coalesce(sum(suggested),0) FROM reviews"
            ).fetchone()
            if stop_reason != "free-space reserve reached" and not STOP:
                export_reviews(db, output, config)
            summary = {
                "schema": VERSION, "eligible_jobs": len(jobs), "processed_jobs": pages,
                "pending_jobs": len(jobs) - pages, "error_jobs": errors, "source_lines": lines,
                "flagged_lines": reviewed, "proposed_lines": proposed, "this_run_updated": updated,
                "this_run_reused": reused, "stop_reason": stop_reason, "updated_at": now(),
                "human_approved": False,
            }
            atomic_json(output / "status.json", summary)
    return summary


def stop(_number, _frame):
    global STOP
    STOP = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-db", type=Path, required=True)
    parser.add_argument("--ocr-root", type=Path, help="first-pass JSON root if the ledger is a snapshot")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wordlist", type=Path, action="append", required=True,
                        help="UTF-8, one English word per line; repeat for regional variants")
    parser.add_argument("--context-zip", type=Path, action="append", required=True)
    parser.add_argument("--image-reviews", type=Path,
                        help="JSONL with source_ocr_sha256, region_id and agent-read image_text")
    parser.add_argument("--limit", type=int, default=0, help="maximum new or changed jobs, 0 for all")
    parser.add_argument("--reserve-gib", type=float, default=20)
    args = parser.parse_args()
    if args.limit < 0 or args.reserve_gib < 0:
        parser.error("limit and free-space reserve must be nonnegative")
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    try:
        summary = run(args)
    except (OSError, ValueError, sqlite3.Error, zipfile.BadZipFile) as exc:
        parser.exit(1, f"{exc}\n")
    print(encoded(summary).decode())
    return int(bool(summary["error_jobs"] or summary["stop_reason"] == "free-space reserve reached"))


if __name__ == "__main__":
    raise SystemExit(main())
