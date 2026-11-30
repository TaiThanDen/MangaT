#!/usr/bin/env python3
"""Build a local, provisional MangaT research shortlist from the collector checkpoint."""
import argparse
import collections
from contextlib import closing
import json
import sqlite3
from pathlib import Path

from collect_mangadex import atomic_json, continuous_ranges, chapter_number, utc_now

QUOTAS = (
    ('romance_life_school', 20, 4, {'Romance', 'Slice of Life', 'School Life'}),
    ('action_adventure', 15, 3, {'Action', 'Adventure'}),
    ('fantasy_isekai', 15, 3, {'Fantasy', 'Isekai'}),
    ('drama_psychology', 15, 3, {'Drama', 'Psychological'}),
    ('mystery_horror', 12, 2, {'Mystery', 'Horror'}),
    ('comedy', 10, 2, {'Comedy'}),
    ('history_scifi_sports_work', 13, 3, {'Historical', 'Sci-Fi', 'Sports', 'Medical', 'Office Workers'}),
)


def read_checkpoint(root):
    database = root / 'automation' / 'state.sqlite3'
    if not database.is_file():
        raise FileNotFoundError(database)
    with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)) as db:
        db.execute('BEGIN')
        states = dict(db.execute('SELECT id, state FROM jobs'))
        works = [json.loads(row[0]) for row in db.execute('SELECT record FROM works')]
    return works, states


def make_candidate(work, states):
    selection = work['selection']
    pair = tuple(selection.get('pair', ()))
    if pair not in (('ja', 'vi'), ('en', 'vi')):
        return None
    chapters = collections.defaultdict(dict)
    for release in selection['chapter_resources']:
        attrs = release['attributes']
        language = attrs['translatedLanguage']
        state = states.get(release['id'])
        if language in pair and state in ('pending', 'partial', 'active', 'complete'):
            number = chapter_number(attrs.get('chapter'))
            if number is not None or selection.get('unnumbered_match'):
                chapters[number][language] = dict(id=release['id'], language=language,
                                                   state=state, pages=attrs['pages'])
    paired = {n: [editions[lang] for lang in pair] for n, editions in chapters.items()
              if all(lang in editions for lang in pair)}
    complete = {n for n, releases in paired.items() if all(r['state'] == 'complete' for r in releases)}
    if not complete:
        return None
    ready_runs = continuous_ranges(complete)
    wide = (max(ready_runs, key=len)[:2] if ready_runs else
            [min(complete, key=lambda n: (n is None, n if n is not None else 0))])
    # Short releases remain useful for breadth, but can starve continuity cases of dialogue.
    substantial = [n for n, releases in paired.items() if min(r["pages"] for r in releases) > 30]
    deep_options = [run[i:i + 22] for run in continuous_ranges(substantial)
                    for i in range(len(run) - 21) if any(n in complete for n in run[i:i + 22])]
    deep = max(deep_options, key=lambda ns: sum(n in complete for n in ns), default=[])
    return dict(work=work, pair=pair, paired=paired, complete=complete, wide=wide, deep=deep)


def build_plan(candidates):
    chosen, used, gaps = [], set(), []
    for track in ('deep', 'wide'):
        pools = {}
        for group, total, deep, tags in QUOTAS:
            pools[group] = [c for c in candidates if c[track] and tags.intersection(c['work'].get('tags', []))]
        for quota in sorted(QUOTAS, key=lambda entry: len(pools[entry[0]])):
            group = quota[0]
            count = quota[2] if track == 'deep' else quota[1] - quota[2]
            candidates_in_group = sorted(pools[group], key=lambda c: (
                c['pair'] != ('ja', 'vi'), -sum(n in c['complete'] for n in c[track]),
                sum(r['pages'] for n in c[track] for r in c['paired'][n] if r['state'] != 'complete'),
                c['work']['source_work_id']))
            available = [c for c in candidates_in_group if c['work']['source_work_id'] not in used][:count]
            if len(available) < count:
                gaps.append(dict(track=track, group=group, missing=count - len(available)))
            for c in available:
                work = c['work']
                used.add(work['source_work_id'])
                chosen.append(dict(work_id=work['source_work_id'], title=work['title'],
                    original_language=work.get('original_language'), genre=group, track=track,
                    pair=c['pair'], chapters=[dict(label=None if n is None else str(n),
                    releases=c['paired'][n]) for n in c[track]]))
    return chosen, gaps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    works, states = read_checkpoint(root)
    candidates = [candidate for work in works if (candidate := make_candidate(work, states)) is not None]
    works, gaps = build_plan(candidates)
    pending = [r for w in works for c in w['chapters'] for r in c['releases'] if r['state'] != 'complete']
    summary = dict(works=len(works), by_track=dict(collections.Counter(w['track'] for w in works)),
                   by_pair=dict(collections.Counter('-'.join(w['pair']) for w in works)),
                   pending_release_count=len(pending), pending_provider_pages=sum(r['pages'] for r in pending),
                   gaps=gaps)
    output = root / 'automation' / 'sample-shortlist.json'
    atomic_json(output, dict(created_at=utc_now(), status='pending_content_review',
                             summary=summary, works=works))
    print(json.dumps(summary, ensure_ascii=False))
    print(output)


if __name__ == '__main__':
    main()
