#!/usr/bin/env python3
"""Find Japanese editions that complement chapters already stored in English and Vietnamese."""
import argparse
from collections import defaultdict
from pathlib import Path
import json
import sqlite3
from contextlib import closing

from collect_mangadex import atomic_json, chapter_number, number_label, utc_now


def volume_label(chapter):
    value = chapter['attributes'].get('volume')
    return str(value).strip() if value is not None and str(value).strip() else None


def find_bridges(jobs, audits, ratings):
    completed = defaultdict(lambda: defaultdict(list))
    japanese = defaultdict(dict)
    for work_id, chapter, state in jobs:
        language = chapter['attributes']['translatedLanguage']
        label = number_label(chapter['attributes'].get('chapter'))
        if language in ('en', 'vi') and state == 'complete':
            completed[(work_id, label)][language].append(chapter)
        if language == 'ja':
            japanese[(work_id, label)][chapter['id']] = (chapter, state, False)
    for audit in audits:
        selection = audit['selection']
        if audit.get('audit_ratings') != ratings or selection.get('pair') != ['ja', 'vi']:
            continue
        for chapter in selection['chapter_resources']:
            if chapter['attributes']['translatedLanguage'] != 'ja':
                continue
            key = (audit['source_work_id'], number_label(chapter['attributes'].get('chapter')))
            _, state, _ = japanese[key].get(chapter['id'], (None, 'not_queued', False))
            japanese[key][chapter['id']] = (chapter, state, True)

    candidates = []
    for (work_id, label), editions in completed.items():
        if not editions['en'] or not editions['vi']:
            continue
        for ja, state, audited in japanese.get((work_id, label), {}).values():
            if state in ('requires_access', 'unavailable'):
                continue
            if label is None and any(len(editions[lang]) != 1 for lang in ('en', 'vi')):
                continue
            if label is None and len(japanese[(work_id, label)]) != 1:
                continue
            compatible = []
            for en in editions['en']:
                for vi in editions['vi']:
                    volumes = {v for release in (ja, en, vi) if (v := volume_label(release)) is not None}
                    if len(volumes) <= 1:
                        compatible.append(dict(en=en['id'], vi=vi['id']))
            if compatible:
                candidates.append(dict(work_id=work_id, chapter=label, japanese_release=ja['id'],
                    japanese_state=state, collector_plan_eligible=audited and state != 'complete',
                    english_vietnamese_options=compatible))
    return sorted(candidates, key=lambda row: (
        row['work_id'], chapter_number(row['chapter']) or 0, row['japanese_release']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--ratings', nargs='+', default=['safe', 'suggestive'],
                        choices=['safe', 'suggestive'])
    args = parser.parse_args()
    auto = args.root.resolve() / 'automation'
    db_path = auto / 'state.sqlite3'
    with closing(sqlite3.connect(db_path.as_uri() + '?mode=ro', uri=True)) as db:
        jobs = [(wid, json.loads(raw), state) for wid, raw, state in db.execute('''
            SELECT work_id, resource, state FROM jobs
            WHERE json_extract(resource, '$.attributes.translatedLanguage') = 'ja'
               OR state = 'complete'
        ''')]
    audits = [json.loads(path.read_text())
              for path in sorted((auto / 'ja-vi-audit' / 'works').glob('*.json'))]
    candidates = find_bridges(jobs, audits, args.ratings)
    path = auto / 'bridge-candidates.json'
    atomic_json(path, dict(created_at=utc_now(), status='pending_scene_alignment',
                           audit_records=len(audits), candidates=candidates))
    print(json.dumps(dict(candidates=len(candidates), audit_records=len(audits),
          already_complete=sum(c['japanese_state'] == 'complete' for c in candidates),
          eligible_for_scoped_download=sum(c['collector_plan_eligible'] for c in candidates))))
    print(path)


if __name__ == '__main__':
    main()
