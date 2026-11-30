#!/usr/bin/env python3
"""Combine a Japanese OCR review with source-linked AI visual decisions.

Outputs remain separate from the input. Every original row is retained either
in active.jsonl or superseded.jsonl. AI decisions are never human approvals.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def identity(row):
    return row['source_ocr'], row['source_sha256'], row['region_id']


def validated_selection(row, original):
    if (row.get('human_approved') is not False or
            row.get('ai_approval', {}).get('approved') is not True or
            row['ai_approval'].get('human_approved') is not False or
            not isinstance(row.get('approved_text'), str) or not row['approved_text'].strip() or
            row.get('asset_sha256') != original.get('asset_sha256') or
            row.get('polygon_px') != original.get('polygon_px')):
        raise ValueError('invalid AI selection or changed source geometry')


def combine(review, selections, replacements):
    originals = {}
    for row in review:
        if 'region_id' not in row:
            continue
        k = identity(row)
        if k in originals:
            raise ValueError(f'duplicate original region: {k}')
        originals[k] = row
    chosen = {}
    for row in selections:
        k = identity(row)
        if k in chosen or k not in originals:
            raise ValueError(f'duplicate or missing selected region: {k}')
        validated_selection(row, originals[k])
        chosen[k] = row
    suppressed = {}
    new_ids = set()
    replacement_boxes = []
    for replacement in replacements:
        page = replacement['source_ocr'], replacement['source_sha256']
        new_id = replacement['new_region_id']
        new_key = *page, new_id
        if (new_key in originals or new_key in new_ids or
                replacement.get('human_approved') is not False or
                replacement.get('approval', {}).get('approved') is not True or
                replacement['approval'].get('human_approved') is not False or
                not isinstance(replacement.get('approved_text'), str) or
                not replacement['approved_text'].strip()):
            raise ValueError(f'invalid replacement: {new_key}')
        new_ids.add(new_key)
        bounds = replacement['bounds_px']
        if len(bounds) != 4 or bounds[0] >= bounds[2] or bounds[1] >= bounds[3]:
            raise ValueError(f'invalid replacement bounds: {new_key}')
        for previous_page, previous_bounds in replacement_boxes:
            if previous_page == page and (
                max(0, min(bounds[2], previous_bounds[2]) - max(bounds[0], previous_bounds[0])) *
                max(0, min(bounds[3], previous_bounds[3]) - max(bounds[1], previous_bounds[1]))
            ):
                raise ValueError(f'overlapping replacements: {new_key}')
        replacement_boxes.append((page, bounds))
        ids = replacement['superseded_region_ids']
        if not ids:
            raise ValueError(f'replacement has no original regions: {new_key}')
        for rid in ids:
            k = *page, rid
            if k not in originals or k in suppressed or k in chosen:
                raise ValueError(f'missing or conflicting superseded region: {k}')
            old = originals[k]
            if old['asset_sha256'] != replacement['asset_sha256']:
                raise ValueError(f'asset changed: {k}')
            xs, ys = zip(*old['polygon_px'])
            if not (bounds[0] <= min(xs) and max(xs) <= bounds[2] and
                    bounds[1] <= min(ys) and max(ys) <= bounds[3]):
                raise ValueError(f'original outside replacement bounds: {k}')
            suppressed[k] = new_id
        # Refuse silent overlap with unlisted regions on the same source page.
        for k, old in originals.items():
            if k[:2] != page or k in suppressed:
                continue
            xs, ys = zip(*old['polygon_px'])
            overlap = max(0, min(bounds[2], max(xs)) - max(bounds[0], min(xs))) * \
                      max(0, min(bounds[3], max(ys)) - max(bounds[1], min(ys)))
            if overlap:
                raise ValueError(f'replacement intersects unlisted region: {k}')
    active, archived = [], []
    for row in review:
        item = dict(row)
        if 'region_id' not in row:
            item['selection_status'] = 'unresolved_source_page'
        else:
            k = identity(row)
            if k in suppressed:
                item['superseded_by'] = suppressed[k]
                archived.append(item)
                continue
            if k in chosen:
                item['selected_text'] = chosen[k]['approved_text']
                item['selection_status'] = 'ai_visual_approved'
                item['ai_approval'] = chosen[k]['ai_approval']
            else:
                item['selection_status'] = 'needs_review'
        active.append(item)
    for replacement in replacements:
        active.append({'schema': 'ja-visual-replacement-1',
                       'source_ocr': replacement['source_ocr'],
                       'source_sha256': replacement['source_sha256'],
                       'asset_sha256': replacement['asset_sha256'],
                       'region_id': replacement['new_region_id'],
                       'bounds_px': replacement['bounds_px'],
                       'superseded_region_ids': replacement['superseded_region_ids'],
                       'reading_order': replacement['reading_order'],
                       'selected_text': replacement['approved_text'],
                       'selection_status': 'ai_visual_approved_resegmented',
                       'ai_approval': replacement['approval'],
                       'human_approved': False})
    return active, archived


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('review', 'selections', 'replacements', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args()
    sources = [args.review.resolve(), args.selections.resolve(), args.replacements.resolve()]
    target = args.output.resolve()
    if any(s == target or s.is_relative_to(target) for s in sources):
        p.error('output must be separate from inputs')
    raw = [s.read_bytes() for s in sources]
    rows = [[json.loads(line) for line in data.splitlines() if line.strip()] for data in raw]
    active, archived = combine(*rows)
    target.mkdir(parents=True, exist_ok=False)
    for name, data in (('active.jsonl', active), ('superseded.jsonl', archived)):
        with (target / name).open('x', encoding='utf-8') as f:
            for row in data:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
    status = {'schema': 'ja-visual-merge-1', 'input_sha256': {
        k: hashlib.sha256(v).hexdigest() for k, v in zip(('review', 'selections', 'replacements'), raw)},
        'original_rows': len(rows[0]), 'active_rows': len(active), 'superseded_rows': len(archived),
        'counts': dict(Counter(x['selection_status'] for x in active)), 'human_approved': False}
    (target / 'status.json').write_text(json.dumps(status, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(status, ensure_ascii=False))


if __name__ == '__main__':
    main()
