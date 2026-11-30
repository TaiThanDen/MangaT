#!/usr/bin/env python3
"""Merge AI image readings into a copy of Vietnamese OCR review data.

Original drafts and unresolved review rows remain unapproved. Approved image
readings are linked to their exact original record and cannot overlap drafts.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def identity(row):
    return row['output'], row['region_id']


def validated_approvals(approvals, review_rows, draft_rows):
    chosen = {}
    for row in approvals:
        k = identity(row)
        evidence = row.get('ai_approval', {})
        if (k in chosen or evidence.get('approved') is not True or
                evidence.get('human_approved') is not False or
                row.get('human_approved') is not False or
                not isinstance(row.get('approved_text'), str) or
                not row['approved_text'].strip()):
            raise ValueError(f'invalid or duplicate AI selection: {k}')
        chosen[k] = row
    seen = set()
    matches = set()
    for row in review_rows:
        k = identity(row)
        if k in seen or row.get('human_approved') is not False or row.get('selected_text') is not None:
            raise ValueError(f'duplicate or preselected review row: {k}')
        seen.add(k)
        if k in chosen:
            original = dict(chosen[k])
            del original['approved_text']; del original['ai_approval']
            if original != row:
                raise ValueError(f'AI selection does not match source revision: {k}')
            matches.add(k)
    if matches != set(chosen):
        raise ValueError('some AI selections were not found in review')
    review_count = len(seen)
    draft_count = 0
    for row in draft_rows:
        k = identity(row)
        if k in seen or row.get('human_approved') is not False:
            raise ValueError(f'duplicate or human-approved draft: {k}')
        seen.add(k)
        draft_count += 1
    return chosen, review_count, draft_count


def lines(path):
    with path.open(encoding='utf-8') as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('review', 'drafts', 'approvals', 'approval-status', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args()
    sources = [args.review.resolve(), args.drafts.resolve(), args.approvals.resolve(),
               args.approval_status.resolve()]
    output = args.output.resolve()
    if any(x == output or x.is_relative_to(output) for x in sources):
        p.error('output must be separate from inputs')
    source_hashes = {name: digest(path) for name, path in zip(
        ('review', 'drafts', 'approvals', 'approval_status'), sources)}
    manifest = json.loads(sources[3].read_text(encoding='utf-8'))
    approvals = list(lines(sources[2]))
    if (manifest.get('source_review_sha256') != source_hashes['review'] or
            manifest.get('human_approved') is not False or
            manifest.get('rows') != len(approvals)):
        raise ValueError('AI selection manifest mismatch')
    chosen, review_count, draft_count = validated_approvals(
        approvals, lines(sources[0]), lines(sources[1]))
    output.mkdir(parents=True, exist_ok=False)
    counts = Counter()
    with (output / 'review.jsonl').open('x', encoding='utf-8') as dest:
        for row in lines(sources[0]):
            k = identity(row)
            if k in chosen:
                row['selected_text'] = chosen[k]['approved_text']
                row['ai_approval'] = chosen[k]['ai_approval']
                row['selection_status'] = 'ai_visual_approved'
            else:
                row['selected_text'] = None
                row['selection_status'] = 'needs_review'
            counts[row['selection_status']] += 1
            dest.write(json.dumps(row, ensure_ascii=False) + '\n')
    shutil.copyfile(sources[1], output / 'unapproved_drafts.jsonl')
    if any(digest(path) != source_hashes[name] for name, path in zip(
            ('review', 'drafts', 'approvals', 'approval_status'), sources)):
        raise ValueError('source changed while writing output')
    if digest(output / 'unapproved_drafts.jsonl') != source_hashes['drafts']:
        raise ValueError('draft copy differs from source')
    result = {'schema': 'vi-visual-merge-1', 'input_sha256': source_hashes,
              'review_rows': review_count, 'draft_rows': draft_count,
              'counts': dict(counts), 'human_approved': False,
              'drafts_status': 'unapproved_drafts'}
    (output / 'status.json').write_text(json.dumps(result, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
