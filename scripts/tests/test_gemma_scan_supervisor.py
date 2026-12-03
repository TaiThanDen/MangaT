import fcntl
import importlib.util
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    'supervisor', Path(__file__).resolve().parents[1] / 'gemma_scan_supervisor.py')
supervisor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(supervisor)


class SupervisorTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.old_out = supervisor.OUT
        supervisor.OUT = Path(self.temp.name)
        self.addCleanup(setattr, supervisor, 'OUT', self.old_out)

    def test_worker_lock_detects_live_owner(self):
        with (supervisor.OUT / 'run.lock').open('a') as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertTrue(supervisor.worker_running())
        self.assertFalse(supervisor.worker_running())

    def test_authentication_errors_require_attention(self):
        with sqlite3.connect(supervisor.OUT / 'progress.sqlite3') as db:
            db.execute('CREATE TABLE readings(state TEXT, evidence TEXT)')
            db.execute('INSERT INTO readings VALUES (?,?)',
                       ('api_error', json.dumps({'error': 'Respan API lỗi HTTP 401'})))
        self.assertTrue(supervisor.recent_permanent_error())
        with sqlite3.connect(supervisor.OUT / 'progress.sqlite3') as db:
            db.execute('DELETE FROM readings')
            db.execute('INSERT INTO readings VALUES (?,?)',
                       ('api_error', json.dumps({'error': 'read operation timed out'})))
        self.assertFalse(supervisor.recent_permanent_error())


if __name__ == '__main__':
    unittest.main()

class RateLimitTest(unittest.TestCase):
    def test_reduction_has_a_floor(self):
        self.assertEqual(supervisor.adjusted_workers(20, 1), 17)
        self.assertEqual(supervisor.adjusted_workers(5, 2), 1)
        self.assertEqual(supervisor.adjusted_workers(20, 0), 20)
