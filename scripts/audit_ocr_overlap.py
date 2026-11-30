#!/usr/bin/env python3
"""Flag OCR regions whose bounding boxes overlap substantially on the same page.

Overlap is a geometry warning, not proof of an incorrect reading. Input is a
Japanese audit review JSONL; output is a separate, reproducible review queue.
"""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path


def box(polygon):
    if len(polygon) < 3:
        raise ValueError('polygon has fewer than three vertices')
    xy = [(float(x), float(y)) for x, y in polygon]
    if not all(math.isfinite(v) for point in xy for v in point):
        raise ValueError('non-finite polygon coordinate')
    xs, ys = zip(*xy)
    bounds = min(xs), min(ys), max(xs), max(ys)
    if bounds[0] >= bounds[2] or bounds[1] >= bounds[3]:
        raise ValueError('empty region bounding box')
    return bounds


def overlap_fraction(a, b):
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    width = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    height = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    return width * height / min(area_a, area_b)


def find_overlaps(rows, threshold=0.5):
    if not 0 < threshold <= 1:
        raise ValueError('threshold must be in (0, 1]')
    pages = defaultdict(list)
    seen = set()
    for row in rows:
        if 'polygon_px' not in row:
            continue
        key = row['source_ocr'], row['source_sha256'], row['region_id']
        if key in seen:
            raise ValueError(f'duplicate source region: {key}')
        seen.add(key)
        pages[key[:2]].append((row, box(row['polygon_px'])))
    for page, regions in sorted(pages.items()):
        regions.sort(key=lambda item: item[0]['region_id'])
        for i, (left, left_box) in enumerate(regions):
            for right, right_box in regions[i + 1:]:
                if left['asset_sha256'] != right['asset_sha256']:
                    raise ValueError(f'inconsistent asset hash for page: {page}')
                overlap = overlap_fraction(left_box, right_box)
                if overlap >= threshold:
                    yield {'source_ocr': page[0], 'source_sha256': page[1],
                           'asset_sha256': left['asset_sha256'],
                           'region_ids': [left['region_id'], right['region_id']],
                           'bounding_boxes': [left_box, right_box],
                           'fraction_of_smaller_box': round(overlap, 6),
                           'human_approved': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--threshold', type=float, default=0.5)
    args = parser.parse_args()
    if args.review.resolve() == args.output.resolve():
        parser.error('output must differ from input')
    raw = args.review.read_bytes()
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    pairs = list(find_overlaps(rows, args.threshold))
    input_sha = hashlib.sha256(raw).hexdigest()
    with args.output.open('x', encoding='utf-8') as dest:
        for pair in pairs:
            pair.update(schema='ocr-overlap-audit-1', input_sha256=input_sha,
                        threshold=args.threshold)
            dest.write(json.dumps(pair, ensure_ascii=False) + '\n')
    affected = {(p['source_ocr'], p['source_sha256'], region)
                for p in pairs for region in p['region_ids']}
    pages = {(p['source_ocr'], p['source_sha256']) for p in pairs}
    print(json.dumps({'pairs': len(pairs), 'regions': len(affected),
                      'pages': len(pages), 'input_sha256': input_sha}))


if __name__ == '__main__':
    main()
