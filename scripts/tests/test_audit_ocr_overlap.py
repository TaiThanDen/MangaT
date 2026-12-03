import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'audit_ocr_overlap.py'
spec = importlib.util.spec_from_file_location('audit_ocr_overlap', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def row(region, x1, y1, x2, y2, page='page', asset='asset'):
    return {'source_ocr': page, 'source_sha256': 'source', 'asset_sha256': asset,
            'region_id': region,
            'polygon_px': [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]}


class OverlapTests(unittest.TestCase):
    def test_nested_overlap_is_reported_but_adjacent_and_other_pages_are_not(self):
        rows = [row('large', 0, 0, 100, 100), row('small', 5, 5, 15, 15),
                row('adjacent', 100, 0, 110, 10), row('other', 0, 0, 100, 100, 'other')]
        pairs = list(module.find_overlaps(rows))
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0]['region_ids'], ['large', 'small'])
        self.assertEqual(pairs[0]['fraction_of_smaller_box'], 1)
        self.assertFalse(pairs[0]['human_approved'])

    def test_half_overlap_and_threshold(self):
        rows = [row('a', 0, 0, 10, 10), row('b', 5, 0, 15, 10)]
        self.assertEqual(len(list(module.find_overlaps(rows))), 1)
        self.assertEqual(len(list(module.find_overlaps(rows, 0.51))), 0)

    def test_invalid_input_rejected(self):
        with self.assertRaises(ValueError):
            list(module.find_overlaps([row('a', 0, 0, 1, 1)] * 2))
        with self.assertRaises(ValueError):
            list(module.find_overlaps([row('a', 0, 0, 0, 1)]))
        with self.assertRaises(ValueError):
            list(module.find_overlaps([row('a', 0, 0, 10, 10),
                                       row('b', 0, 0, 10, 10, asset='wrong')]))
        with self.assertRaises(ValueError):
            list(module.find_overlaps([], float('nan')))


if __name__ == '__main__':
    unittest.main()
