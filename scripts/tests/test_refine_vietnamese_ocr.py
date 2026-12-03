"""Second-opinion OCR invariants, using synthetic data and a mocked local binary."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1]))
import refine_vietnamese_ocr as M

TSV = "level\tconf\ttext\n1\t-1\t\n5\t92\tNaoto\n5\t88\tđúng\n"


class RefinementTests(unittest.TestCase):
    def test_tsv_only_uses_word_records_and_preserves_unicode(self):
        self.assertEqual(M.parse_tsv(TSV), ("Naoto đúng", 90.0))

    def test_empty_detection_is_distinct_from_invalid_engine_output(self):
        self.assertEqual(M.parse_tsv("level\tconf\ttext\n1\t-1\t\n"), ("", None))
        with self.assertRaisesRegex(ValueError, "malformed TSV"):
            M.parse_tsv("plain text that is not TSV")

    def test_unicode_normalization_does_not_remove_diacritic_disagreement(self):
        self.assertEqual(M.normalized(" ĐU\u0301NG  "), M.normalized("đúng"))
        self.assertNotEqual(M.normalized("dúng"), M.normalized("đúng"))

    def test_refinement_preserves_first_pass_and_never_auto_approves(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "processing").mkdir()
            asset = root / "image.png"
            Image.new("RGB", (100, 60), "white").save(asset)
            first = {"sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
                "regions": [{"id": "text-1", "text": "Naoto dúng", "polygon_px": [[0, 0], [70, 0], [70, 20], [0, 20]]}]}
            source = root / "processing/ocr.json"
            source.write_text(json.dumps(first))
            before = source.read_bytes()
            task = {"source": "ocr.json", "source_sha": hashlib.sha256(before).hexdigest(),
                    "asset": "image.png", "page_ids": '["page-1"]'}
            config = {"root": str(root), "tesseract": "/test/tesseract", "tessdata": "/test/models", "library_dir": None,
                      "signature": "s"}
            with patch.object(M.subprocess, "run", return_value=SimpleNamespace(stdout=TSV.encode())):
                output = M.refine(task, config)
            self.assertEqual(source.read_bytes(), before)
            line = output["lines"][0]
            self.assertEqual(line["first_pass_text"], "Naoto dúng")
            self.assertEqual(line["second_pass_text"], "Naoto đúng")
            self.assertTrue(line["needs_review"])
            self.assertIsNone(line["selected_text"])
            self.assertFalse(output["human_approved"])
            task["source_sha"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "revision changed"):
                M.refine(task, config)

    def test_crop_clamps_bounds_and_rejects_nonfinite_geometry(self):
        from PIL import Image
        image = Image.new("RGB", (100, 50), "white")
        crop, bounds = M.crop_line(image, [[0, 0], [100, 0], [100, 50], [0, 50]])
        self.assertEqual(bounds, (0, 0, 100, 50))
        self.assertEqual(crop.size, (224, 124))
        with self.assertRaisesRegex(ValueError, "invalid text polygon"):
            M.crop_line(image, [[float("nan"), 0]] * 4)


if __name__ == "__main__":
    unittest.main()
