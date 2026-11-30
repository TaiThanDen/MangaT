"""Offline policy/integrity checks for the research collector; no real manga fixtures."""
import concurrent.futures
import decimal
import importlib.util
from pathlib import Path
import tempfile
import types
import unittest
import threading
import httpx
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('collect_mangadex', Path(__file__).parents[1] / 'collect_mangadex.py')
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def release(number, language, group='group', volume=None, external=None, unavailable=False):
    return {'id': f'{language}-{group}-{number}-{volume}', 'type': 'chapter',
            'attributes': {'chapter': str(number) if number is not None else None,
                           'volume': volume, 'translatedLanguage': language, 'pages': 12,
                           'externalUrl': external, 'isUnavailable': unavailable,
                           'version': 1, 'updatedAt': '2026-11-17'},
            'relationships': [{'type': 'scanlation_group', 'id': group}]}


class SelectionTests(unittest.TestCase):
    resource = {'id': 'real-story', 'attributes': {'originalLanguage': 'en',
                'availableTranslatedLanguages': ['ja', 'vi', 'en']}}

    def test_japanese_audit_finds_late_contiguous_pair_without_adding_english(self):
        entries = [release(n, language) for language in ('ja', 'vi', 'en')
                   for n in [*range(23, 45), 46]]
        result = MODULE.select_work(self.resource, entries, japanese_audit=True)
        self.assertEqual(result['pair'], ['ja', 'vi'])
        self.assertEqual(result['integer_run'], {'start': 23, 'end': 44, 'length': 22})
        self.assertEqual(len(result['chapter_resources']), 44)
        self.assertFalse(MODULE.select_work(
            self.resource, [release(1, 'en'), release(1, 'vi')], japanese_audit=True)['eligible'])

    def test_false_language_flag_does_not_create_eligible_work(self):
        result = MODULE.select_work(self.resource, [release(1, 'en')])
        self.assertFalse(result['eligible'])

    def test_gap_45_to_65_is_not_downloaded_as_continuous(self):
        entries = [release(n, language) for language in ['ja', 'vi']
                   for n in [*range(1, 46), *range(65, 71)]]
        result = MODULE.select_work(self.resource, entries)
        self.assertEqual(result['integer_run'], {'start': 1, 'end': 45, 'length': 45})
        self.assertNotIn('65', result['selected_labels'])
        self.assertIn([46, 64], result['detected_integer_gaps'])

    def test_group_union_cannot_manufacture_continuity(self):
        entries = [release(1, 'vi', 'a'), release(3, 'vi', 'a'), release(2, 'vi', 'b')]
        entries += [release(n, 'en', 'e') for n in range(1, 4)]
        result = MODULE.select_work(self.resource, entries)
        self.assertEqual(result['selected_groups']['vi'], ['a'])
        self.assertEqual(result['selected_labels'], ['1'])

    def test_Japanese_pair_has_priority_and_does_not_relabel_original(self):
        entries = [release(1, language) for language in ['ja', 'vi', 'en']]
        result = MODULE.select_work(self.resource, entries)
        self.assertEqual(result['pair'], ['ja', 'vi'])
        self.assertEqual(self.resource['attributes']['originalLanguage'], 'en')
        self.assertEqual({c['attributes']['translatedLanguage'] for c in result['chapter_resources']}, {'ja','vi','en'})

    def test_unavailable_and_external_releases_are_excluded(self):
        entries = [release(1, 'en'), release(1, 'vi', external='https://publisher.example/chapter'),
                   release(2, 'vi', unavailable=True)]
        self.assertFalse(MODULE.select_work(self.resource, entries)['eligible'])

    def test_missing_opening_and_reset_volume_numbers_are_not_merged(self):
        self.assertFalse(MODULE.select_work(self.resource, [release(65, 'vi'), release(65, 'en')])['eligible'])
        entries = [release(1, 'vi', volume='1'), release(1, 'vi', volume='2'), release(1, 'en')]
        self.assertFalse(MODULE.select_work(self.resource, entries)['eligible'])

    def test_decimal_chapters_do_not_hide_missing_integers(self):
        entries = [release(n, language) for language in ['en','vi'] for n in ['1','1.5','3']]
        result = MODULE.select_work(self.resource, entries)
        self.assertEqual(result['integer_run']['end'], 1)
        self.assertEqual(result['selected_labels'], ['1'])

    def test_optional_third_language_also_stops_at_gap(self):
        entries = [release(n, language) for language in ['ja','vi'] for n in range(1,5)]
        entries += [release(1,'en'),release(3,'en')]
        result = MODULE.select_work(self.resource, entries)
        english = [c for c in result['chapter_resources'] if c['attributes']['translatedLanguage']=='en']
        self.assertEqual([c['attributes']['chapter'] for c in english], ['1'])

    def test_missing_range_in_one_language_is_not_hidden_by_the_other(self):
        entries = [release(n,'ja') for n in range(1,71)]
        entries += [release(n,'vi') for n in [*range(1,46),*range(65,71)]]
        result = MODULE.select_work(self.resource, entries)
        self.assertEqual(result['integer_run']['end'],45)
        self.assertIn([46,64],result['gaps_by_selected_language']['vi'])


class IntegrityTests(unittest.TestCase):
    def test_high_ceiling_warms_up_instead_of_starting_at_40(self):
        gate = MODULE.AdaptiveImageGate(40, start_rps=6)
        self.assertEqual(gate.current_rps, 6)
        for _ in range(10000): gate.feedback(True)
        self.assertEqual(gate.current_rps, 40)
        gate.feedback(False)
        self.assertEqual(gate.current_rps, 20)

    def test_image_rate_stays_reduced_after_errors_and_survives_resume(self):
        gate = MODULE.AdaptiveImageGate(40, start_rps=6, hold_after_error=True)
        gate.feedback(False)
        for _ in range(10000): gate.feedback(True)
        self.assertEqual(gate.current_rps, 3)
        resumed = MODULE.AdaptiveImageGate(40, hold_after_error=True, learned_rps=gate.learned_rps)
        for _ in range(10000): resumed.feedback(True)
        self.assertEqual(resumed.current_rps, 3)
        resumed.feedback(False)
        self.assertEqual(resumed.current_rps, 1.5)

    def test_stable_image_pace_uses_time_not_success_count(self):
        clock = [100.0]
        with patch.object(MODULE.time, 'monotonic', side_effect=lambda: clock[0]):
            gate = MODULE.StableImageGate(8)
            for _ in range(10000): gate.feedback(True)
            self.assertEqual(gate.current_rps, 5)
            clock[0] += 180
            gate.feedback(True)
            self.assertAlmostEqual(gate.current_rps, 5.5)
            for _ in range(20):
                clock[0] += 180
                for _ in range(30): gate.feedback(True)
            self.assertEqual(gate.current_rps, 8)

    def test_429_burst_reduces_once_and_retains_safe_bound_on_resume(self):
        clock = [100.0]
        with patch.object(MODULE.time, 'monotonic', side_effect=lambda: clock[0]):
            gate = MODULE.StableImageGate(8, start_rps=8)
            for _ in range(40): gate.feedback(False, status=429)
            self.assertEqual(gate.current_rps, 4)
            saved = gate.snapshot()
            self.assertEqual(saved['failed_rps'], 8)
            self.assertAlmostEqual(saved['learned_ceiling'], 6.4)
            gate = MODULE.StableImageGate(8, start_rps=saved['current_rps'],
                learned_ceiling=saved['learned_ceiling'], failed_rps=saved['failed_rps'])
            for _ in range(30):
                clock[0] += 180
                for _ in range(30): gate.feedback(True)
            self.assertAlmostEqual(gate.current_rps, 6.4)
            gate.feedback(False, status=429)
            self.assertAlmostEqual(gate.snapshot()['learned_ceiling'], 5.12)

    def test_image_cooldown_does_not_count_as_stable_download_time(self):
        clock = [100.0]
        with patch.object(MODULE.time, 'monotonic', side_effect=lambda: clock[0]):
            gate = MODULE.StableImageGate(8)
            gate.cooldown(60)
            clock[0] = 280
            for _ in range(100): gate.feedback(True)
            self.assertEqual(gate.current_rps, 5)
            clock[0] = 340
            gate.feedback(True)
            self.assertAlmostEqual(gate.current_rps, 5.5)

    def test_429_default_is_20_seconds_but_server_guidance_wins(self):
        collector = MODULE.Collector.__new__(MODULE.Collector)
        collector.api_gate = unittest.mock.Mock()
        collector.image_gate = unittest.mock.Mock()
        collector.event = unittest.mock.Mock()
        for headers, expected in [({},20), ({'retry-after':'60'},60), ({'retry-after':'invalid'},20)]:
            collector.source_cooldown(headers)
            collector.image_gate.cooldown.assert_called_with(expected)
            collector.api_gate.cooldown.assert_called_with(expected)

    def test_shared_gate_waits_until_cooldown_expires(self):
        clock, waited = [100.0], []
        class Stop:
            def wait(self, seconds):
                waited.append(seconds); clock[0] += seconds; return False
        with patch.object(MODULE.time,'monotonic',side_effect=lambda:clock[0]):
            gate = MODULE.RateGate(.5)
            gate.cooldown(12)
            gate.wait(Stop())
        self.assertEqual(waited,[12])

    def test_adaptive_image_rate_backs_off_and_never_exceeds_ceiling(self):
        gate = MODULE.AdaptiveImageGate(6)
        self.assertEqual(gate.current_rps, 6)
        gate.feedback(False)
        self.assertEqual(gate.current_rps, 3)
        for _ in range(5000): gate.feedback(True)
        self.assertAlmostEqual(gate.current_rps, 6)
        for _ in range(100): gate.feedback(False)
        self.assertEqual(gate.current_rps, 1)

    def test_first_halt_cause_is_not_replaced_by_cancelled_workers(self):
        collector = MODULE.Collector.__new__(MODULE.Collector)
        collector.halt_reason = None
        collector.halt_lock = threading.Lock()
        collector.stop = threading.Event()
        collector.halt('API HTTP 400 at metadata page')
        collector.halt('Stopped')
        self.assertEqual(collector.halt_reason, 'API HTTP 400 at metadata page')

    def test_transient_400_is_retried_and_error_body_is_kept(self):
        class NoWaitEvent(threading.Event):
            def wait(self, timeout=None): return self.is_set()
        calls, events = [], []
        def server(request):
            calls.append(request)
            return httpx.Response(400, json={'result':'error','detail':'temporary'}) if len(calls)==1 else httpx.Response(200,json={'result':'ok','data':[]})
        with tempfile.TemporaryDirectory() as directory:
            collector = MODULE.Collector.__new__(MODULE.Collector)
            collector.root = Path(directory)
            collector.client = httpx.Client(transport=httpx.MockTransport(server))
            collector.stop = NoWaitEvent()
            collector.api_gate = MODULE.AdaptiveImageGate(2)
            collector.api_gate.wait = lambda stop: None
            collector.home_gate = MODULE.RateGate(0)
            collector.event = lambda kind, **fields: events.append({'kind':kind, **fields})
            data, receipt = collector.json_get('/manga', ttl=0)
            collector.client.close()
            self.assertEqual(len(calls), 2)
            self.assertEqual(data['result'], 'ok')
            self.assertTrue(any(e['kind']=='api_error_response' and 'temporary' in e['body_excerpt'] for e in events))
            self.assertTrue((collector.root/receipt['path']).exists())

    def test_api_429_cools_down_without_lowering_image_learned_ceiling(self):
        calls = []
        def server(request):
            calls.append(request)
            return (httpx.Response(429, headers={'retry-after':'60'}) if len(calls)==1
                    else httpx.Response(200,json={'result':'ok','data':[]}))
        with tempfile.TemporaryDirectory() as directory:
            collector = MODULE.Collector.__new__(MODULE.Collector)
            collector.root = Path(directory)
            collector.stop = threading.Event()
            collector.api_gate = MODULE.AdaptiveImageGate(MODULE.API_RPS_CEILING,
                start_rps=MODULE.API_RPS_START, minimum_rps=.25)
            collector.api_gate.wait = lambda stop: None
            collector.image_gate = MODULE.StableImageGate(8)
            collector.source_cooldown = unittest.mock.Mock()
            collector.event = unittest.mock.Mock()
            with httpx.Client(transport=httpx.MockTransport(server)) as client:
                collector.client = client
                data, _ = collector.json_get('/manga', ttl=0)
            self.assertEqual(data['result'], 'ok')
            collector.source_cooldown.assert_called_once()
            self.assertEqual(collector.api_gate.current_rps, 1)
            self.assertEqual(collector.image_gate.current_rps, 5)
            self.assertIsNone(collector.image_gate.snapshot()['learned_ceiling'])
            for _ in range(10000): collector.api_gate.feedback(True)
            self.assertEqual(collector.api_gate.current_rps, 4)

    def test_scoped_claim_leaves_legacy_queue_pending(self):
        with tempfile.TemporaryDirectory() as directory:
            state = MODULE.State(Path(directory) / 'state.sqlite3')
            try:
                for cid in ('old', 'chosen'):
                    state.db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,?,?,?,?)',
                                     (cid, 'work', '{}', 'pending', 0, 0, 0, None, 'now'))
                self.assertEqual(state.claim('["chosen"]')['id'], 'chosen')
                self.assertIsNone(state.claim('["chosen"]'))
                self.assertEqual(state.claim()['id'], 'old')
            finally:
                state.db.close()

    def test_parallel_budget_never_overshoots(self):
        with tempfile.TemporaryDirectory() as directory:
            budget = MODULE.StorageBudget(Path(directory), 100, 0)
            def consume(_):
                try: budget.consume(30); return True
                except MODULE.LimitReached: return False
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
                accepted = list(executor.map(consume, range(20)))
            self.assertEqual(sum(accepted), 3)
            self.assertEqual(budget.received, 90)

    def test_sql_claim_is_unique_across_threads(self):
        with tempfile.TemporaryDirectory() as directory:
            state = MODULE.State(Path(directory) / 'state.sqlite3')
            state.db.execute('INSERT INTO jobs(id,work_id,resource,wave,tier,ordinal,updated_at) VALUES(?,?,?,?,?,?,?)',
                             ('chapter','work','{}',0,0,0,'now'))
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
                claimed = list(executor.map(lambda _: state.claim(), range(8)))
            self.assertEqual(sum(row is not None for row in claimed), 1)

    def test_corrupted_saved_page_is_not_reused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); asset = root/'image.jpg'; asset.write_bytes(b'original')
            page = {'page_index_1based':1,'source_filename':'one.jpg','asset_path':'image.jpg',
                    'sha256':MODULE.hash_file(asset)}
            state = MODULE.State(root/'state.sqlite3');state.save_page('chapter',page)
            collector = MODULE.Collector.__new__(MODULE.Collector)
            collector.root, collector.state, collector.legacy_pages = root, state, {}
            self.assertIsNotNone(collector.saved_page('chapter',1,'one.jpg'))
            asset.write_bytes(b'corrupted')
            self.assertIsNone(collector.saved_page('chapter',1,'one.jpg'))


if __name__ == '__main__':
    unittest.main()
