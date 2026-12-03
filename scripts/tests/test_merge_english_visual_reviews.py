import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'merge_english_visual_reviews.py'
spec = importlib.util.spec_from_file_location('merge_english_visual_reviews', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def row(rid):
    return {'job_id': 'j', 'region_id': rid, 'source_ocr_sha256': 'a',
            'asset_sha256': 'b', 'original_text': 'l am', 'selected_text': None,
            'human_approved': False}


def approved(r):
    return dict(r, approved_text='I am',
                ai_approval={'approved': True, 'human_approved': False})


class MergeTests(unittest.TestCase):
    def test_selection_and_unreviewed_rows_preserved(self):
        a, b = row('a'), row('b')
        out = list(m.merge([a, b], [approved(a)]))
        self.assertEqual(out[0]['selected_text'], 'I am')
        self.assertEqual(out[0]['selection_status'], 'ai_visual_approved')
        self.assertIsNone(out[1]['selected_text'])
        self.assertEqual(out[1]['selection_status'], 'needs_review')
        self.assertFalse(out[0]['human_approved'])

    def test_stale_source_and_duplicate_are_rejected(self):
        a = row('a'); selection = approved(a); selection['asset_sha256'] = 'changed'
        with self.assertRaises(ValueError): list(m.merge([a], [selection]))
        with self.assertRaises(ValueError): list(m.merge([a, a], []))
        with self.assertRaises(ValueError): list(m.merge([a], [approved(a), approved(a)]))

    def test_invalid_approval_and_preselected_input_are_rejected(self):
        a = row('a'); selection = approved(a); selection['ai_approval']['approved'] = False
        with self.assertRaises(ValueError): list(m.merge([a], [selection]))
        a['selected_text'] = 'unexpected'
        with self.assertRaises(ValueError): list(m.merge([a], []))


if __name__ == '__main__':
    unittest.main()
