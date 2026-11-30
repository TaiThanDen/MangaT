#!/usr/bin/env python3
"""Local, resumable research processing. Never changes acquisition manifests/assets."""
from __future__ import annotations

import argparse
import concurrent.futures as futures
import contextlib
import datetime as dt
import fcntl
import hashlib
import importlib.metadata
import io
import json
import multiprocessing
import os
from pathlib import Path
import shutil
import signal
import sqlite3
import time

VERSION = "md-processing-1"
GIB = 1024 ** 3
ENGINES = {}
STOP = False
MODEL_FILES = {
    "det": "ch_PP-OCRv4_det_mobile.onnx",
    "cls": "ch_ppocr_mobile_v2.0_cls_mobile.onnx",
    "latin": "latin_PP-OCRv5_rec_mobile.onnx",
    "japan": "japan_PP-OCRv4_rec_mobile.onnx",
}


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("wb") as stream:
        stream.write(encoded(value) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def inside(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("asset path leaves research root")
    return path


def engine(route, model_dir, local=True):
    from rapidocr import ModelType, OCRVersion, RapidOCR
    parameters = {
        "Global.model_root_dir": str(model_dir), "Global.log_level": "error",
        "Global.text_score": 0.30, "Global.max_side_len": 2000,
        "EngineConfig.onnxruntime.intra_op_num_threads": 1,
        "EngineConfig.onnxruntime.inter_op_num_threads": 1,
        "Det.ocr_version": OCRVersion.PPOCRV4, "Det.model_type": ModelType.MOBILE,
        "Rec.ocr_version": OCRVersion.PPOCRV4 if route == "japan" else OCRVersion.PPOCRV5,
        "Rec.model_type": ModelType.MOBILE, "Rec.lang_type": route,
    }
    if local:
        for component, name in (("Det", "det"), ("Cls", "cls"), ("Rec", route)):
            model = model_dir / MODEL_FILES[name]
            if not model.is_file():
                raise FileNotFoundError(f"Run --prepare-models first: {model.name}")
            parameters[component + ".model_path"] = str(model)
    return RapidOCR(params=parameters)


def prepare_models(model_dir):
    import numpy as np
    model_dir.mkdir(parents=True, exist_ok=True)
    # Recognition/classification are lazy: explicitly invoke them, even without detected text.
    for route in ("latin", "japan"):
        recognizer = engine(route, model_dir, local=False)
        recognizer(np.full((48, 160, 3), 255, dtype=np.uint8), use_det=False)
        recognizer(np.full((128, 128, 3), 255, dtype=np.uint8))
    missing = [name for name in MODEL_FILES.values() if not (model_dir / name).is_file()]
    if missing:
        raise RuntimeError(f"Model preparation incomplete: {missing}")
    atomic_json(model_dir / "provenance.json", {
        "prepared_at": now(), "rapidocr": importlib.metadata.version("rapidocr"),
        "source": "RapidAI/RapidOCR v3.10.0 default_models.yaml / ModelScope",
        "files": {name: hashlib.sha256((model_dir / name).read_bytes()).hexdigest()
                  for name in MODEL_FILES.values()},
    })


def init_worker():
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[name] = "1"
    import cv2
    cv2.setNumThreads(1)
    # Lower priority so the desktop and concurrent downloader stay responsive.
    with contextlib.suppress(OSError):
        os.nice(5)


def visual_feature(image, regions):
    from PIL import Image, ImageDraw, ImageStat
    masked = image.convert("L")
    draw = ImageDraw.Draw(masked)
    for region in regions:
        draw.polygon([tuple(point) for point in region["polygon_px"]], fill=255)
    small = masked.resize((17, 16), Image.Resampling.LANCZOS)
    pixels = list(small.get_flattened_data())
    bits = [pixels[y * 17 + x] > pixels[y * 17 + x + 1]
            for y in range(16) for x in range(16)]
    code = sum(int(value) << index for index, value in enumerate(bits))
    thumb = masked.resize((16, 16), Image.Resampling.BOX)
    return {"dhash256": f"{code:064x}", "gray16": list(thumb.get_flattened_data()),
            "stddev": round(ImageStat.Stat(thumb).stddev[0], 3)}


def extract(task):
    from PIL import Image
    import numpy as np
    started = time.monotonic()
    data = Path(task["asset"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != task["sha"]:
        raise ValueError("asset SHA-256 mismatch; source left untouched")
    with Image.open(io.BytesIO(data)) as source:
        if source.width * source.height > 80_000_000:
            raise ValueError("image exceeds 80 megapixel processing limit")
        source.load()
        image = source.convert("RGB")
    width, height = image.size
    scale = min(1.0, 1600 / max(width, height))
    resized = image.resize((max(1, round(width * scale)), max(1, round(height * scale))))
    # RapidOCR returns coordinates in its input frame; map back using actual rounded sizes.
    route = task["route"]
    if route not in ENGINES:
        ENGINES[route] = engine(route, Path(task["models"]))
    result = ENGINES[route](np.asarray(resized)[:, :, ::-1].copy())
    regions = []
    for index, (box, text, score) in enumerate(zip(
            [] if result.boxes is None else result.boxes,
            () if result.txts is None else result.txts,
            () if result.scores is None else result.scores)):
        polygon = [[round(float(x) * width / resized.width, 3),
                    round(float(y) * height / resized.height, 3)] for x, y in box]
        regions.append({"id": f"text-{index + 1:04d}", "polygon_px": polygon,
                        "polygon_normalized": [[x / width, y / height] for x, y in polygon],
                        "text": text, "recognition_score": round(float(score), 5),
                        "kind": "detected_text_line", "speaker": None,
                        "reading_order": None, "human_approved": False})
    flags = []
    if not regions:
        flags.append("no_text_detected_or_non_dialogue_page")
    if any(r["recognition_score"] < 0.75 for r in regions):
        flags.append("low_ocr_score")
    if any(max(p[1] for p in r["polygon_px"]) - min(p[1] for p in r["polygon_px"]) >
           1.7 * max(1, max(p[0] for p in r["polygon_px"]) - min(p[0] for p in r["polygon_px"]))
           for r in regions):
        flags.append("vertical_text_needs_review")
    if route == "japan" and not any(any("\u3040" <= c <= "\u30ff" or "\u3400" <= c <= "\u9fff"
                                        for c in r["text"]) for r in regions):
        flags.append("japanese_metadata_without_detected_japanese_script")
    return {"schema": VERSION, "sha256": task["sha"], "route": route,
            "config_signature": task["signature"], "created_at": now(),
            "width": width, "height": height, "regions": regions,
            "feature": visual_feature(image, regions), "review_flags": flags,
            "reading_order_status": "unresolved", "balloon_segmentation": "not_run",
            "panel_segmentation": "not_run", "emotion_inference": "not_run",
            "extraction_quality": "unassessed_draft_scores_do_not_prove_accuracy",
            "human_approved": False, "elapsed_seconds": round(time.monotonic() - started, 3)}


def open_db(path):
    database = sqlite3.connect(path)
    database.row_factory = sqlite3.Row
    # DELETE journal works on the research disk's exFAT; one coordinator owns writes.
    database.executescript("""
        PRAGMA journal_mode=DELETE;
        CREATE TABLE IF NOT EXISTS manifests(path TEXT PRIMARY KEY, stamp TEXT, error TEXT);
        CREATE TABLE IF NOT EXISTS chapters(id TEXT PRIMARY KEY, work TEXT, language TEXT,
            label TEXT, volume TEXT, manifest TEXT, fingerprint TEXT);
        CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, sha TEXT, route TEXT,
            asset TEXT, status TEXT, output TEXT, error TEXT, attempts INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS pages(chapter TEXT, position INTEGER, page_id TEXT,
            job TEXT, data TEXT, PRIMARY KEY(chapter,position));
        CREATE INDEX IF NOT EXISTS pages_job ON pages(job);
        CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status);
        CREATE TABLE IF NOT EXISTS reviews(id TEXT PRIMARY KEY, kind TEXT, evidence TEXT,
            flags TEXT, state TEXT DEFAULT 'pending_agent_review');
        CREATE TABLE IF NOT EXISTS alignments(id TEXT PRIMARY KEY, fingerprint TEXT, output TEXT);
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
    """)
    if "priority" not in {row[1] for row in database.execute("PRAGMA table_info(jobs)")}:
        database.execute("ALTER TABLE jobs ADD COLUMN priority TEXT DEFAULT ''")
        database.execute("""UPDATE jobs SET priority=(SELECT min(c.work || '|' ||
            coalesce(c.volume,'') || '|' || coalesce(c.label,'~') || '|' || c.language || '|' ||
            printf('%06d',p.position)) FROM pages p JOIN chapters c ON p.chapter=c.id WHERE p.job=jobs.id)""")
    database.execute("CREATE INDEX IF NOT EXISTS jobs_priority ON jobs(status,priority)")
    database.execute("UPDATE jobs SET status='pending' WHERE status='running'")
    database.commit()
    return database


def review(database, key, kind, evidence, flags):
    database.execute("INSERT INTO reviews(id,kind,evidence,flags) VALUES(?,?,?,?) "
                     "ON CONFLICT(id) DO UPDATE SET evidence=excluded.evidence,flags=excluded.flags",
                     (key, kind, encoded(evidence).decode(), encoded(flags).decode()))


def discover(database, root, signature):
    known = {r["path"]: r["stamp"] for r in database.execute("SELECT * FROM manifests")}
    changed = 0
    for manifest in sorted((root / "normalized/acquisitions").glob("*.json")):
        stat = manifest.stat()
        stamp = f"{stat.st_mtime_ns}:{stat.st_size}"
        relative = str(manifest.relative_to(root))
        if known.get(relative) == stamp:
            continue
        try:
            raw = manifest.read_bytes()
            chapter = json.loads(raw)
            if chapter.get("status") != "complete":
                continue
            language = chapter["language"]
            if language not in {"ja", "en", "vi"}:
                continue
            pages = chapter["pages"]
            positions = [p["page_index_1based"] for p in pages]
            if not pages or positions != list(range(1, len(pages) + 1)):
                raise ValueError("missing, repeated or unordered page positions")
            if len(pages) != chapter["expected_page_count_delivery"]:
                raise ValueError("manifest delivery page count mismatch")
            route = "japan" if language == "ja" else "latin"
            rows = []
            for page in pages:
                asset = inside(root, page["asset_path"])
                sha = page["sha256"]
                if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
                    raise ValueError("invalid source SHA-256")
                key = digest([signature, route, sha])
                rows.append((key, sha, route, str(asset), page))
            identifier = chapter["chapter_id"]
            database.execute("INSERT OR REPLACE INTO chapters VALUES(?,?,?,?,?,?,?)", (
                identifier, chapter["work_id"], language, chapter.get("chapter_label"),
                chapter.get("volume_label"), relative, hashlib.sha256(raw).hexdigest()))
            database.execute("DELETE FROM pages WHERE chapter=?", (identifier,))
            for key, sha, route, asset, page in rows:
                priority = "|".join([chapter["work_id"], str(chapter.get("volume_label") or ""),
                    str(chapter.get("chapter_label") or "~"), language, f"{page['page_index_1based']:06d}"])
                database.execute("INSERT OR IGNORE INTO jobs(id,sha,route,asset,status,priority) VALUES(?,?,?,?,'pending',?)",
                                 (key, sha, route, asset, priority))
                database.execute("INSERT INTO pages VALUES(?,?,?,?,?)", (identifier,
                    page["page_index_1based"], page["page_id"], key, encoded(page).decode()))
            flags = []
            if len({p["sha256"] for p in pages}) != len(pages):
                flags.append("duplicate_asset_within_release")
            if chapter.get("expected_page_count_chapter_metadata") != len(pages):
                flags.append("metadata_delivery_count_disagreement")
            if chapter.get("chapter_label") is None:
                flags.append("unnumbered_release_requires_identity_review")
            if flags:
                review(database, "chapter:" + identifier, "chapter", {"manifest": relative}, flags)
            database.execute("INSERT OR REPLACE INTO manifests VALUES(?,?,NULL)", (relative, stamp))
            changed += 1
        except (ValueError, KeyError, OSError, TypeError) as error:
            database.execute("INSERT OR REPLACE INTO manifests VALUES(?,?,?)", (relative, stamp, str(error)))
            review(database, "manifest:" + relative, "invalid_manifest", {"manifest": relative}, [str(error)])
    database.commit()
    return changed


def distance(left, right):
    hamming = (int(left["dhash256"], 16) ^ int(right["dhash256"], 16)).bit_count() / 256
    gray = sum(abs(a - b) for a, b in zip(left["gray16"], right["gray16"])) / (256 * 255)
    return 0.65 * hamming + 0.35 * gray


def align_sequence(left, right):
    """Monotonic visual candidate matching; gap transitions allow extra/missing pages."""
    n, m = len(left), len(right)
    gap = 0.20
    costs = [[0.0] * (m + 1) for _ in range(n + 1)]
    moves = {}
    for i in range(1, n + 1):
        costs[i][0] = i * gap
        moves[i, 0] = "left"
    for j in range(1, m + 1):
        costs[0][j] = j * gap
        moves[0, j] = "right"
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            value = distance(left[i - 1], right[j - 1])
            # Blank pages are weak evidence even when their hashes are identical.
            if min(left[i - 1]["stddev"], right[j - 1]["stddev"]) < 10:
                value = max(value, 0.41)
            cost, move = min((costs[i - 1][j - 1] + value, "match"),
                             (costs[i - 1][j] + gap, "left"),
                             (costs[i][j - 1] + gap, "right"))
            costs[i][j], moves[i, j] = cost, move
    pairs, unmatched_left, unmatched_right = [], [], []
    i, j = n, m
    while i or j:
        move = moves[i, j]
        if move == "match":
            value = distance(left[i - 1], right[j - 1])
            pairs.append({"left_index_0based": i - 1, "right_index_0based": j - 1,
                          "visual_distance": round(value, 5),
                          "status": "candidate" if value <= 0.22 else "uncertain"})
            i, j = i - 1, j - 1
        elif move == "left":
            unmatched_left.append(i - 1)
            i -= 1
        else:
            unmatched_right.append(j - 1)
            j -= 1
    return list(reversed(pairs)), sorted(unmatched_left), sorted(unmatched_right)


def align_ready(database, output, write, limit=20):
    chapters = database.execute("""SELECT c.* FROM chapters c JOIN pages p ON p.chapter=c.id
        JOIN jobs j ON j.id=p.job GROUP BY c.id HAVING min(j.status='complete')=1""").fetchall()
    groups = {}
    for chapter in chapters:
        if chapter["label"] is not None:
            groups.setdefault((chapter["work"], chapter["volume"], chapter["label"]), []).append(chapter)
    count = 0
    for group in groups.values():
        for left in (c for c in group if c["language"] in {"ja", "en"}):
            for right in (c for c in group if c["language"] == "vi"):
                key = digest([VERSION, left["id"], right["id"]])
                fingerprint = digest([left["fingerprint"], right["fingerprint"]])
                previous = database.execute("SELECT fingerprint FROM alignments WHERE id=?", (key,)).fetchone()
                if previous and previous[0] == fingerprint:
                    continue
                sides = []
                for chapter in (left, right):
                    rows = database.execute("SELECT p.*,j.output FROM pages p JOIN jobs j ON j.id=p.job "
                                            "WHERE chapter=? ORDER BY position", (chapter["id"],)).fetchall()
                    sides.append([(row["page_id"], json.loads((output / row["output"]).read_text())) for row in rows])
                if max(map(len, sides)) > 250:
                    review(database, "alignment:" + key, "alignment", {"chapters": [left["id"], right["id"]]},
                           ["release_over_250_pages_needs_manual_alignment"])
                    continue
                pairs, missing_left, missing_right = align_sequence(
                    [item[1]["feature"] for item in sides[0]], [item[1]["feature"] for item in sides[1]])
                for pair in pairs:
                    pair["left_page_id"] = sides[0][pair["left_index_0based"]][0]
                    pair["right_page_id"] = sides[1][pair["right_index_0based"]][0]
                record = {"schema": VERSION, "work_id": left["work"], "chapters": [left["id"], right["id"]],
                          "edition_languages": [left["language"], right["language"]],
                          "original_language": None, "method": "text_masked_visual_monotonic_candidates",
                          "scores_calibrated": False, "human_approved": False,
                          "pairs": pairs, "unmatched_left_indices": missing_left,
                          "unmatched_right_indices": missing_right, "created_at": now(),
                          "text_alignment": "not_run", "semantic_assessment": "not_run"}
                relative = f"alignments/{key[:2]}/{key}.json"
                write(output / relative, record)
                flags = ["visual_correspondence_not_semantically_verified"]
                if missing_left or missing_right:
                    flags.append("missing_credit_split_or_merged_pages_need_review")
                if any(p["status"] == "uncertain" for p in pairs):
                    flags.append("uncertain_page_match")
                review(database, "alignment:" + key, "alignment", {"output": relative}, flags)
                database.execute("INSERT OR REPLACE INTO alignments VALUES(?,?,?)", (key, fingerprint, relative))
                database.commit()
                count += 1
                if count >= limit:
                    return count
    return count


class Budget:
    def __init__(self, output, reserve, maximum):
        self.output, self.reserve, self.maximum = output, reserve, maximum
        self.used = sum(p.stat().st_size for p in output.rglob("*") if p.is_file())
        self.database_initial_size = self.database_size()

    def database_size(self):
        return sum(path.stat().st_size for path in self.output.glob("state.sqlite3*") if path.is_file())
        self.database_initial_size = self.database_size()

    def database_size(self):
        return sum(p.stat().st_size for p in self.output.glob("state.sqlite3*") if p.is_file())

    def check(self, extra=0):
        if shutil.disk_usage(self.output).free - extra < self.reserve:
            raise RuntimeError("free-space reserve reached; resume after storage is available")
        if self.used + self.database_size() - self.database_initial_size + extra > self.maximum:
            raise RuntimeError("processing output budget reached")

    def write(self, path, value):
        size = len(encoded(value)) + 1
        self.check(size + 1024 * 1024)  # atomic replacement and database journal headroom
        old_size = path.stat().st_size if path.exists() else 0
        atomic_json(path, value)
        self.used += size - old_size


def run(args):
    global STOP
    root = args.root.resolve()
    if not (root / "normalized/acquisitions").is_dir():
        raise ValueError("acquisition directory missing; verify that the data disk is mounted")
    output = root / "processing"
    output.mkdir(exist_ok=True)
    with (output / "processor.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.prepare_models:
            prepare_models(args.models)
            return
        models = {name: hashlib.sha256((args.models / name).read_bytes()).hexdigest()
                  for name in MODEL_FILES.values()}
        config = {"version": VERSION, "rapidocr": importlib.metadata.version("rapidocr"),
                  "onnxruntime": importlib.metadata.version("onnxruntime"), "models": models,
                  "max_image_side": 1600, "threads_per_model": 1, "ocr_min_score": 0.30}
        signature = digest(config)
        database = open_db(output / "state.sqlite3")
        old = database.execute("SELECT value FROM settings WHERE key='signature'").fetchone()
        if old and old[0] != signature:
            raise RuntimeError("processing configuration changed; archive processing/ before a new run")
        database.execute("INSERT OR REPLACE INTO settings VALUES('signature',?)", (signature,))
        database.commit()
        # A crash or manual cleanup must not leave completed DB rows pointing at absent results.
        for row in database.execute("SELECT id,sha,output FROM jobs WHERE status='complete'").fetchall():
            try:
                cached = json.loads((output / row["output"]).read_text())
                if cached.get("sha256") != row["sha"] or cached.get("config_signature") != signature:
                    raise ValueError("cached OCR signature/hash mismatch")
            except (OSError, ValueError, TypeError):
                database.execute("UPDATE jobs SET status='pending',output=NULL WHERE id=?", (row["id"],))
        if args.retry_failed:
            database.execute("UPDATE jobs SET status='pending',error=NULL WHERE status='failed'")
        database.commit()
        budget = Budget(output, args.reserve_gib * GIB, args.max_output_gib * GIB)
        budget.check()
        budget.write(output / "config.json", config)
        started = now()
        processed = 0
        active = {}
        last_scan = last_align = last_status = 0
        state, reason = "running", None
        def stop(signum, frame):
            global STOP
            STOP = True
        signal.signal(signal.SIGTERM, stop)
        signal.signal(signal.SIGINT, stop)
        try:
            with futures.ProcessPoolExecutor(max_workers=args.workers,
                    mp_context=multiprocessing.get_context("spawn"), initializer=init_worker) as pool:
                while not STOP:
                    tick = time.monotonic()
                    if tick - last_scan >= args.poll_seconds:
                        budget.check()
                        discover(database, root, signature)
                        last_scan = time.monotonic()
                    if tick - last_align >= 30:
                        align_ready(database, output, budget.write)
                        last_align = time.monotonic()
                    if tick - last_status >= 10:
                        counts = dict(database.execute("SELECT status,count(*) FROM jobs GROUP BY status").fetchall())
                        budget.check()
                        atomic_json(output / "status.json", {"pid": os.getpid(), "state": state,
                            "started_at": started, "updated_at": now(), "workers": args.workers,
                            "jobs": counts, "processed_this_run": processed,
                            "page_references": database.execute("SELECT count(*) FROM pages").fetchone()[0],
                            "alignment_candidates": database.execute("SELECT count(*) FROM alignments").fetchone()[0],
                            "review_queue": database.execute("SELECT count(*) FROM reviews WHERE state='pending_agent_review'").fetchone()[0],
                            "free_bytes": shutil.disk_usage(output).free, "stop_reason": reason})
                        last_status = tick
                    slots = args.workers * 2 - len(active)
                    if args.limit:
                        slots = min(slots, args.limit - processed - len(active))
                    if slots > 0:
                        # First acquire one whole release; this also makes early alignment/review possible.
                        pending = database.execute("SELECT * FROM jobs WHERE status='pending' ORDER BY priority,rowid LIMIT ?", (slots,)).fetchall()
                        for job in pending:
                            budget.check()
                            task = dict(job) | {"models": str(args.models), "signature": signature}
                            active[pool.submit(extract, task)] = job["id"]
                            database.execute("UPDATE jobs SET status='running',attempts=attempts+1 WHERE id=?", (job["id"],))
                        database.commit()
                    if not active:
                        if args.limit and processed >= args.limit or not args.watch:
                            break
                        time.sleep(min(2, args.poll_seconds))
                        continue
                    done, _ = futures.wait(active, timeout=1, return_when=futures.FIRST_COMPLETED)
                    for future in done:
                        key = active.pop(future)
                        try:
                            result = future.result()
                        except Exception as error:
                            database.execute("UPDATE jobs SET status='failed',error=? WHERE id=?", (str(error)[:1000], key))
                            review(database, "job:" + key, "extraction_failure", {"job": key}, [str(error)[:1000]])
                        else:
                            relative = f"ocr/{key[:2]}/{key}.json"
                            budget.write(output / relative, result)
                            database.execute("UPDATE jobs SET status='complete',output=?,error=NULL WHERE id=?", (relative, key))
                            if result["review_flags"]:
                                review(database, "job:" + key, "ocr", {"job": key, "output": relative}, result["review_flags"])
                        database.commit()
                        processed += 1
                # Finish in-flight jobs on a stop signal, but leave uncheckpointed claims resumable.
        except (RuntimeError, OSError, sqlite3.Error, ValueError) as error:
            state, reason = "stopped", str(error)
        finally:
            database.execute("UPDATE jobs SET status='pending' WHERE status='running'")
            database.commit()
            if state == "running":
                state = "stopped" if STOP else "batch_complete"
            counts = dict(database.execute("SELECT status,count(*) FROM jobs GROUP BY status").fetchall())
            atomic_json(output / "status.json", {"pid": os.getpid(), "state": state,
                "started_at": started, "updated_at": now(), "workers": args.workers,
                "jobs": counts, "processed_this_run": processed, "stop_reason": reason})
            database.close()
        print(json.dumps({"state": state, "jobs": counts, "processed_this_run": processed, "reason": reason}))
        if reason:
            raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--models", required=True, type=Path)
    parser.add_argument("--prepare-models", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--watch", action="store_true", help="also discover newly completed manifests")
    parser.add_argument("--poll-seconds", type=int, default=60)
    parser.add_argument("--limit", type=int, default=0, help="bounded smoke test; 0 processes all pending assets")
    parser.add_argument("--retry-failed", action="store_true", help="explicitly retry failed assets after fixing their cause")
    parser.add_argument("--reserve-gib", type=float, default=20)
    parser.add_argument("--max-output-gib", type=float, default=8)
    args = parser.parse_args()
    if not 1 <= args.workers <= 16 or args.poll_seconds < 10 or args.limit < 0:
        parser.error("workers must be 1..16, poll >=10s and limit >=0")
    if args.reserve_gib < 0 or args.max_output_gib <= 0:
        parser.error("invalid storage budgets")
    run(args)


if __name__ == "__main__":
    main()
