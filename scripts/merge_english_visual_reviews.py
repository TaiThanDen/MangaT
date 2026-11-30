#!/usr/bin/env python3
"""Apply source-linked AI visual readings to an English OCR review queue.

This handles the review queue only, not the unflagged source corpus. Input
records remain unchanged; all unselected rows continue to need review.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def key(row):
    return row['job_id'], row['region_id']


def merge(review, approvals):
    originals = {}
    for row in review:
        k = key(row)
        if k in originals:
            raise ValueError(f'duplicate review region: {k}')
        if row.get('human_approved') is not False or row.get('selected_text') is not None:
            raise ValueError(f'unexpected selected or approval state: {k}')
        originals[k] = row
    chosen = {}
    for approval in approvals:
        k = key(approval)
        if k in chosen or k not in originals:
            raise ValueError(f'duplicate or missing approved region: {k}')
        metadata = approval.get('ai_approval', {})
        text = approval.get('approved_text')
        if (metadata.get('approved') is not True or metadata.get('human_approved') is not False
                or not isinstance(text, str) or not text.strip()):
            raise ValueError(f'invalid AI approval: {k}')
        stripped = dict(approval)
        del stripped['ai_approval']; del stripped['approved_text']
        if stripped != originals[k]:
            raise ValueError(f'approval source revision mismatch: {k}')
        chosen[k] = approval
    for row in review:
        k = key(row)
        result = dict(row)
        if k in chosen:
            result['selected_text'] = chosen[k]['approved_text']
            result['selection_status'] = 'ai_visual_approved'
            result['ai_approval'] = chosen[k]['ai_approval']
        else:
            result['selection_status'] = 'needs_review'
        yield result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--review', type=Path, required=True)
    p.add_argument('--approvals', type=Path, required=True)
    p.add_argument('--approval-status', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    sources = [args.review.resolve(), args.approvals.resolve(), args.approval_status.resolve()]
    output = args.output.resolve()
    if any(x == output or x.is_relative_to(output) for x in sources):
        p.error('output must be separate from inputs')
    raw = [p.read_bytes() for p in sources]
    status = json.loads(raw[2]);review_sha = hashlib.sha256(raw[0]).hexdigest()
    if status.get('source_review_sha256') != review_sha or status.get('human_approved') is not False:
        raise ValueError('approval manifest does not match review revision')
    review = [json.loads(x) for x in raw[0].splitlines() if x.strip()]
    approvals = [json.loads(x) for x in raw[1].splitlines() if x.strip()]
    if status.get('rows') != len(approvals):
        raise ValueError('approval manifest row count mismatch')
    merged = list(merge(review, approvals))
    output.mkdir(parents=True, exist_ok=False)
    with (output / 'review.jsonl').open('x', encoding='utf-8') as f:
        for row in merged:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    result = {'schema': 'en-visual-merge-1', 'scope': 'flagged_review_queue_only',
              'input_sha256': {k: hashlib.sha256(v).hexdigest() for k, v in
                               zip(('review', 'approvals', 'approval_status'), raw)},
              'rows': len(merged), 'counts': dict(Counter(r['selection_status'] for r in merged)),
              'human_approved': False}
    (output / 'status.json').write_text(json.dumps(result, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
