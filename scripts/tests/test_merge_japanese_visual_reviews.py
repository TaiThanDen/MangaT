import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'merge_japanese_visual_reviews.py'
spec = importlib.util.spec_from_file_location('merge_japanese_visual_reviews', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def row(rid, x):
    return {'source_ocr': 'page', 'source_sha256': 'rev', 'asset_sha256': 'img',
            'region_id': rid, 'polygon_px': [[x, 0], [x+2, 0], [x+2, 2], [x, 2]],
            'selected_text': None, 'human_approved': False}


def selected(r, text):
    return dict(r, approved_text=text,
                ai_approval={'approved': True, 'human_approved': False})


def replacement(ids, bounds):
    return {'source_ocr': 'page', 'source_sha256': 'rev', 'asset_sha256': 'img',
            'new_region_id': 'bubble', 'bounds_px': bounds, 'superseded_region_ids': ids,
            'approved_text': '読み', 'reading_order': 'vertical_columns_right_to_left',
            'human_approved': False, 'approval': {'approved': True, 'human_approved': False}}


class MergeTests(unittest.TestCase):
    def test_preserves_unreviewed_and_archives_only_replaced_rows(self):
        a, b, c = row('a', 0), row('b', 3), row('c', 10)
        active, archived = m.combine([a, b, c], [selected(c, '文字')],
                                     [replacement(['a', 'b'], [0, 0, 5, 2])])
        self.assertEqual(len(active), 2)
        self.assertEqual({r['region_id'] for r in archived}, {'a', 'b'})
        self.assertEqual({r['selected_text'] for r in active}, {'文字', '読み'})
        self.assertTrue(all(r['human_approved'] is False for r in active))

    def test_rejects_selected_superseded_and_unlisted_overlap(self):
        a, b = row('a', 0), row('b', 3)
        with self.assertRaises(ValueError):
            m.combine([a, b], [selected(a, 'x')], [replacement(['a'], [0, 0, 2, 2])])
        with self.assertRaises(ValueError):
            m.combine([a, b], [], [replacement(['a'], [0, 0, 5, 2])])

    def test_rejects_mismatched_source_and_unapproved_selection(self):
        a = row('a', 0)
        bad = selected(a, 'x'); bad['asset_sha256'] = 'changed'
        with self.assertRaises(ValueError):
            m.combine([a], [bad], [])
        bad = selected(a, 'x'); bad['ai_approval']['approved'] = False
        with self.assertRaises(ValueError):
            m.combine([a], [bad], [])


if __name__ == '__main__':
    unittest.main()
