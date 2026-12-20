import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_dispatch as dispatch
import nx_worker as worker

NOW = 1_800_000_000
PACKET = dict(schema=1, project='demo', component='api', control='application-rollback',
              sequence=10, revision='a' * 40, owner='qa-engineer', mode='read-only', permissions=[])
OK = json.dumps(dict(reproduced=True, review_required=True, approval_granted=False,
                     deployment_authorized=False))


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, NX_DISPATCH_SECRET='d' * 40,
                              NX_DISPATCH_DB=self.folder.name + '/dispatch.sqlite',
                              NX_SECRET_SHOULD_NOT_LEAK='leak-me')
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.folder.cleanup()

    def envelope(self):
        return dispatch.issue(PACKET, 'nx-worker', ttl=3600, now=NOW)

    def child(self, code):
        return [sys.executable, '-c', code]

    def test_success_single_attempt(self):
        result = worker.run_assignment(self.envelope(), 'db', 'repo', _now=NOW + 10,
                                       _command=self.child(f"print({OK!r})"))
        self.assertEqual(result['state'], 'completed')
        self.assertEqual(len(result['attempts']), 1)
        self.assertTrue(result['result']['reproduced'])
        self.assertFalse(result['approval_granted'])

    def test_denial_never_retried(self):
        result = worker.run_assignment(self.envelope(), 'db', 'repo', _now=NOW + 10,
                                       _command=self.child(f"import sys; print({OK!r}); sys.exit(2)"))
        self.assertEqual(result['returncode'], 2)
        self.assertEqual(len(result['attempts']), 1)

    def test_transient_failure_retried_once(self):
        marker = self.folder.name + '/count'
        code = (f"import pathlib,sys; p=pathlib.Path({marker!r}); "
                f"n=int(p.read_text()) if p.exists() else 0; p.write_text(str(n+1)); "
                f"print({OK!r}) if n else sys.exit(1)")
        result = worker.run_assignment(self.envelope(), 'db', 'repo', _now=NOW + 10,
                                       _command=self.child(code))
        self.assertEqual(len(result['attempts']), 2)
        self.assertEqual(result['returncode'], 0)

    def test_timeout_kills_and_retries_within_limit(self):
        result = worker.run_assignment(self.envelope(), 'db', 'repo', _now=NOW + 10, timeout=1,
                                       _command=self.child("import time; time.sleep(30)"))
        self.assertEqual(result['state'], 'timeout')
        self.assertEqual(len(result['attempts']), 2)

    def test_environment_scrubbed(self):
        code = "import json,os; print(json.dumps(dict(keys=sorted(os.environ), review_required=True, approval_granted=False, deployment_authorized=False)))"
        result = worker.run_assignment(self.envelope(), 'db', 'repo', _now=NOW + 10,
                                       _command=self.child(code))
        self.assertNotIn('NX_SECRET_SHOULD_NOT_LEAK', result['result']['keys'])
        self.assertNotIn('NX_DISPATCH_SECRET', result['result']['keys'])

    def test_unauthenticated_envelope_denied_before_execution(self):
        envelope = self.envelope()
        envelope['packet']['control'] = 'data-restore'
        with self.assertRaises(ValueError):
            worker.run_assignment(envelope, 'db', 'repo', _now=NOW + 10,
                                  _command=self.child("raise SystemExit(99)"))


if __name__ == '__main__':
    unittest.main()
