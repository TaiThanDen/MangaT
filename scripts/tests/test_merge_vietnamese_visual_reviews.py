import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / 'merge_vietnamese_visual_reviews.py'
spec = importlib.util.spec_from_file_location('merge_vietnamese_visual_reviews', path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def row(region):
    return {'output': 'page', 'region_id': region, 'second_text': 'du',
            'human_approved': False}


def approved(r):
    return dict(r, approved_text='đủ',
                ai_approval={'approved': True, 'human_approved': False})


class MergeTests(unittest.TestCase):
    def test_disjoint_drafts_and_exact_review_selection(self):
        a, b, c = row('a'), row('b'), row('c')
        selected, review_count, draft_count = m.validated_approvals([approved(a)], [a, b], [c])
        self.assertEqual((review_count, draft_count), (2, 1))
        self.assertEqual(selected[('page', 'a')]['approved_text'], 'đủ')

    def test_rejects_overlap_and_missing_selection(self):
        a, b = row('a'), row('b')
        with self.assertRaises(ValueError): m.validated_approvals([approved(a)], [a], [a])
        with self.assertRaises(ValueError): m.validated_approvals([approved(b)], [a], [])
        with self.assertRaises(ValueError): m.validated_approvals([approved(a), approved(a)], [a], [])

    def test_rejects_stale_or_human_approved_records(self):
        a = row('a'); selection = approved(a); selection['second_text'] = 'changed'
        with self.assertRaises(ValueError): m.validated_approvals([selection], [a], [])
        a['human_approved'] = True
        with self.assertRaises(ValueError): m.validated_approvals([], [a], [])


if __name__ == '__main__':
    unittest.main()
