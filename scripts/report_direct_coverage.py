#!/usr/bin/env python3
"""Report downloaded JA/VI release coverage, excluding external releases."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import sqlite3


def valid_asset(root, item):
    try:
        path = (root / item['asset_path']).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            return False
        h = hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                h.update(block)
        return h.hexdigest() == item['sha256']
    except (OSError, KeyError, ValueError):
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plan', type=Path, required=True)
    ap.add_argument('--root', type=Path, action='append', required=True)
    ap.add_argument('--verify-assets', action='store_true')
    ap.add_argument('--work-id', action='append', help='limit to these MangaDex work IDs')
    args = ap.parse_args()
    plan = json.loads(args.plan.read_text())
    results = {w['work_id']: {'title': next(iter(w['title'].values())), 'releases': {}}
               for w in plan['works'] if not args.work_id or w['work_id'] in args.work_id}
    for root in args.root:
        db = sqlite3.connect(f'file:{root / "automation/state.sqlite3"}?mode=ro', uri=True)
        for work_id, item in results.items():
            for release_id, raw, state in db.execute('SELECT id,resource,state FROM jobs WHERE work_id=?', (work_id,)):
                resource = json.loads(raw); attr = resource['attributes']
                if attr.get('externalUrl') or not attr.get('pages'):
                    continue
                lang = attr.get('translatedLanguage')
                if lang not in ('ja', 'vi', 'en'):
                    continue
                entry = item['releases'].setdefault(release_id, {'id': release_id, 'language': lang,
                    'chapter': attr.get('chapter'), 'volume': attr.get('volume'), 'states': [],
                    'complete_verified': False, 'page_count': None, 'asset_hashes_verified': False})
                entry['states'].append(state)
                if state != 'complete':
                    continue
                pages = [json.loads(r[0]) for r in db.execute('SELECT record FROM pages WHERE chapter_id=? ORDER BY page_index', (release_id,))]
                consistent = bool(pages) and [p.get('page_index_1based') for p in pages] == list(range(1, len(pages)+1)) and len(pages) == attr['pages']
                verified = consistent and args.verify_assets and all(valid_asset(root, p) for p in pages)
                entry['page_count'] = len(pages)
                entry['complete_verified'] |= consistent and (not args.verify_assets or verified)
                entry['asset_hashes_verified'] |= verified
        db.close()
    for work in results.values():
        releases = list(work.pop('releases').values())
        good = [r for r in releases if r['complete_verified']]
        work['complete_direct_counts'] = dict(collections.Counter(r['language'] for r in good))
        work['incomplete_direct_counts'] = dict(collections.Counter(r['language'] for r in releases if not r['complete_verified']))
        def labels(lang):
            return {(r['volume'], r['chapter']) for r in good if r['language'] == lang and r['chapter'] is not None}
        match = labels('ja') & labels('vi')
        work['shared_numbered_chapter_candidates'] = [{'volume':v,'chapter':c} for v,c in sorted(match, key=str)]
        work['unnumbered_ja_vi_needs_review'] = any(r['language']=='ja' and r['chapter'] is None for r in good) and any(r['language']=='vi' and r['chapter'] is None for r in good)
        work['releases'] = releases
    print(json.dumps({'schema': 'direct-coverage-1', 'scope': 'known queued direct releases only; no claim about complete MangaDex feed',
        'asset_hashes_checked': args.verify_assets, 'number_matches_are_candidates_not_semantic_verification': True,
        'works': results}, ensure_ascii=False))


if __name__ == '__main__':
    main()
