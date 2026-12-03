"""Offline processing invariants using generated fixtures, not manga assets/models."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

SPEC = importlib.util.spec_from_file_location("process_mangadex", Path(__file__).parents[1] / "process_mangadex.py")
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


def feature(bits, shade=100, deviation=40):
    return {"dhash256": f"{bits:064x}", "gray16": [shade] * 256, "stddev": deviation}


class ProcessingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "normalized/acquisitions").mkdir(parents=True)
        self.output = self.root / "processing"
        self.output.mkdir()
        self.database = M.open_db(self.output / "state.sqlite3")

    def tearDown(self):
        self.database.close()
        self.temporary.cleanup()

    def chapter(self, identifier="en", language="en", work="work-1", label="1", pages=2):
        entries = []
        for index in range(1, pages + 1):
            sha = hashlib.sha256(f"{identifier}-{index}".encode()).hexdigest()
            entries.append({"page_id": f"{identifier}:{index}", "page_index_1based": index,
                            "sha256": sha, "asset_path": f"assets/{sha}.jpg"})
        value = {"status": "complete", "chapter_id": identifier, "work_id": work,
                 "language": language, "chapter_label": label, "volume_label": None,
                 "expected_page_count_delivery": pages, "expected_page_count_chapter_metadata": pages,
                 "pages": entries}
        self.save(value)
        return value

    def save(self, value):
        path = self.root / "normalized/acquisitions" / (value["chapter_id"] + ".json")
        path.write_text(json.dumps(value))

    def test_discovery_is_idempotent_and_resume_reclaims_inflight(self):
        self.chapter()
        self.assertEqual(M.discover(self.database, self.root, "signature"), 1)
        self.assertEqual(M.discover(self.database, self.root, "signature"), 0)
        self.assertEqual(self.database.execute("SELECT count(*) FROM jobs").fetchone()[0], 2)
        self.database.execute("UPDATE jobs SET status='running'")
        self.database.commit()
        second = M.open_db(self.output / "state.sqlite3")
        self.assertEqual(second.execute("SELECT count(*) FROM jobs WHERE status='pending'").fetchone()[0], 2)
        second.close()

    def test_incomplete_release_never_enters_processing(self):
        chapter = self.chapter()
        chapter["status"] = "partial"
        self.save(chapter)
        M.discover(self.database, self.root, "s")
        self.assertEqual(self.database.execute("SELECT count(*) FROM jobs").fetchone()[0], 0)

    def test_invalid_positions_and_asset_escape_are_rejected(self):
        chapter = self.chapter()
        chapter["pages"][1]["page_index_1based"] = 4
        self.save(chapter)
        M.discover(self.database, self.root, "s")
        self.assertEqual(self.database.execute("SELECT count(*) FROM jobs").fetchone()[0], 0)
        chapter["pages"][1]["page_index_1based"] = 2
        chapter["pages"][1]["asset_path"] = "../../outside.jpg"
        self.save(chapter)
        M.discover(self.database, self.root, "s")
        self.assertEqual(self.database.execute("SELECT count(*) FROM jobs").fetchone()[0], 0)
        self.assertIsNotNone(self.database.execute("SELECT error FROM manifests").fetchone()[0])

    def test_hash_cache_shared_across_latin_languages_but_not_japanese(self):
        a = self.chapter()
        b = self.chapter("vi", "vi")
        b["pages"] = a["pages"]
        self.save(b)
        c = self.chapter("ja", "ja")
        c["pages"] = a["pages"]
        self.save(c)
        M.discover(self.database, self.root, "s")
        self.assertEqual(self.database.execute("SELECT count(*) FROM pages").fetchone()[0], 6)
        self.assertEqual(self.database.execute("SELECT count(*) FROM jobs").fetchone()[0], 4)

    def test_inserted_credit_page_does_not_shift_all_matches(self):
        full = (1 << 256) - 1
        a, b, credit = feature(0, 20), feature(full, 150), feature(int("aa" * 32, 16), 255)
        pairs, left, right = M.align_sequence([a, b], [credit, a, b])
        self.assertEqual([(p["left_index_0based"], p["right_index_0based"]) for p in pairs], [(0, 1), (1, 2)])
        self.assertEqual(left, [])
        self.assertEqual(right, [0])

    def test_blank_pages_are_not_alignment_evidence(self):
        blank = feature(0, 255, 0)
        pairs, left, right = M.align_sequence([blank], [blank])
        self.assertFalse(pairs)
        self.assertEqual(left, [0])
        self.assertEqual(right, [0])

    def finish_jobs(self):
        for row in self.database.execute("SELECT * FROM jobs").fetchall():
            path = "ocr/" + row["id"] + ".json"
            M.atomic_json(self.output / path, {"feature": feature(0)})
            self.database.execute("UPDATE jobs SET status='complete', output=? WHERE id=?", (path, row["id"]))
        self.database.commit()

    def test_alignment_never_crosses_work_or_unknown_chapter(self):
        self.chapter("en", "en", "work-1")
        self.chapter("vi", "vi", "work-2")
        self.chapter("null-en", "en", "work-3", None)
        self.chapter("null-vi", "vi", "work-3", None)
        M.discover(self.database, self.root, "s")
        self.finish_jobs()
        self.assertEqual(M.align_ready(self.database, self.output, M.atomic_json), 0)

    def test_alignment_candidates_preserve_page_evidence_and_are_not_approved(self):
        self.chapter("en", "en")
        self.chapter("vi", "vi")
        M.discover(self.database, self.root, "s")
        self.finish_jobs()
        self.assertEqual(M.align_ready(self.database, self.output, M.atomic_json), 1)
        row = self.database.execute("SELECT * FROM alignments").fetchone()
        result = json.loads((self.output / row["output"]).read_text())
        self.assertFalse(result["human_approved"])
        self.assertIsNone(result["original_language"])
        self.assertEqual(result["pairs"][0]["left_page_id"], "en:1")
        self.assertEqual(M.align_ready(self.database, self.output, M.atomic_json), 0)

    def test_corrupt_source_is_not_sent_to_ocr_or_rewritten(self):
        asset = self.root / "corrupt.jpg"
        asset.write_bytes(b"not the expected source")
        with patch.object(M, "engine") as engine:
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                M.extract({"asset": str(asset), "sha": "0" * 64})
            engine.assert_not_called()
        self.assertEqual(asset.read_bytes(), b"not the expected source")

    def test_rounded_resize_coordinates_return_to_original_frame(self):
        from PIL import Image
        import numpy as np
        asset = self.root / "generated.png"
        Image.new("RGB", (1003, 2001), "white").save(asset)
        result = SimpleNamespace(boxes=np.array([[[0, 0], [802, 0], [802, 1600], [0, 1600]]]),
                                 txts=("generated fixture",), scores=(0.99,))
        with patch.dict(M.ENGINES, {"latin": lambda value: result}, clear=True):
            output = M.extract({"asset": str(asset), "sha": hashlib.sha256(asset.read_bytes()).hexdigest(),
                                "route": "latin", "signature": "s"})
        self.assertEqual(output["regions"][0]["polygon_px"][2], [1003.0, 2001.0])
        self.assertEqual(output["regions"][0]["polygon_normalized"][2], [1.0, 1.0])
        self.assertIsNone(output["regions"][0]["reading_order"])
        self.assertFalse(output["human_approved"])

    def test_budget_stops_before_writing_and_accounts_database_growth(self):
        budget = M.Budget(self.output, 0, 2_000_000)
        with patch.object(M.shutil, "disk_usage", return_value=SimpleNamespace(free=10)):
            with self.assertRaisesRegex(RuntimeError, "reserve"):
                budget.write(self.output / "blocked.json", {"text": "x"})
        self.assertFalse((self.output / "blocked.json").exists())
        budget.maximum = budget.used + 10
        with (self.output / "state.sqlite3").open("ab") as stream:
            stream.write(b"x" * 100)
        with self.assertRaisesRegex(RuntimeError, "output budget"):
            budget.check()


if __name__ == "__main__":
    unittest.main()
