import copy
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_dispatch as dispatch

ENV = dict(NX_DISPATCH_SECRET='d' * 40, NX_PROVIDER_SECRET='p' * 40)
PACKET = dict(schema=1, project='demo', component='api', control='application-rollback',
              sequence=10, revision='a' * 40, owner='qa-engineer', mode='read-only', permissions=[])
NOW = 1_800_000_000


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.db = self.folder.name + '/dispatch.sqlite'
        self.env = patch.dict(os.environ, ENV)
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.folder.cleanup()

    def test_issue_verify_and_replay_denied(self):
        envelope = dispatch.issue(PACKET, 'claude-code', ttl=3600, now=NOW)
        self.assertEqual(dispatch.verify(envelope, 'claude-code', db_path=self.db, now=NOW + 10), PACKET)
        with self.assertRaises(ValueError):
            dispatch.verify(envelope, 'claude-code', db_path=self.db, now=NOW + 20)

    def test_tamper_audience_expiry_and_revocation_denied(self):
        envelope = dispatch.issue(PACKET, 'codex', ttl=3600, now=NOW)
        tampered = copy.deepcopy(envelope)
        tampered['packet']['control'] = 'data-restore'
        with self.assertRaises(ValueError):
            dispatch.verify(tampered, 'codex', db_path=self.db, now=NOW + 10)
        with self.assertRaises(ValueError):
            dispatch.verify(envelope, 'claude-code', db_path=self.db, now=NOW + 10)
        with self.assertRaises(ValueError):
            dispatch.verify(envelope, 'codex', db_path=self.db, now=NOW + 7200)
        dispatch.revoke(envelope['nonce'], db_path=self.db, now=NOW + 10)
        with self.assertRaises(ValueError):
            dispatch.verify(envelope, 'codex', db_path=self.db, now=NOW + 20)

    def test_signed_return_accepted_once(self):
        envelope = dispatch.issue(PACKET, 'muse', ttl=3600, now=NOW)
        response = dict(schema=1, disposition='gap', evidence_ids=['case-1'])
        signed = dispatch.sign_return(envelope, response)
        self.assertEqual(dispatch.verify_return(envelope, signed, 'muse', db_path=self.db, now=NOW + 10), response)
        with self.assertRaises(ValueError):  # replay: nonce already consumed
            dispatch.verify_return(envelope, signed, 'muse', db_path=self.db, now=NOW + 20)

    def test_return_with_wrong_provider_key_denied(self):
        envelope = dispatch.issue(PACKET, 'muse', ttl=3600, now=NOW)
        with patch.dict(os.environ, NX_PROVIDER_SECRET='x' * 40):
            signed = dispatch.sign_return(envelope, dict(schema=1))
        with self.assertRaises(ValueError):
            dispatch.verify_return(envelope, signed, 'muse', db_path=self.db, now=NOW + 10)

    def test_weak_or_missing_secret_refused(self):
        with patch.dict(os.environ, NX_DISPATCH_SECRET='short'):
            with self.assertRaises(ValueError):
                dispatch.issue(PACKET, 'codex', now=NOW)
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                dispatch.issue(PACKET, 'codex', now=NOW)


if __name__ == '__main__':
    unittest.main()
