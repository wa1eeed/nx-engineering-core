import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_office as app


class LoginLockoutTests(unittest.TestCase):
    def setUp(self):
        app.FAILURES.clear()
        app.SESSIONS.clear()
        self.env = patch.dict(
            os.environ,
            NX_EMAIL='owner@example.invalid',
            NX_PASSWORD='synthetic-test-password',
        )
        self.env.start()

    def tearDown(self):
        self.env.stop()
        app.FAILURES.clear()
        app.SESSIONS.clear()

    def fail(self, client, count=1):
        result = None
        for _ in range(count):
            result = app.check_login('owner@example.invalid', 'wrong', client)
        return result

    def test_failures_from_one_ip_do_not_block_owner_from_another(self):
        token, locked = self.fail('203.0.113.10', app.LOGIN_FAILURE_LIMIT)
        self.assertIsNone(token)
        self.assertTrue(locked)
        # The locked address stays locked even with correct credentials.
        token, locked = app.check_login(
            'owner@example.invalid', 'synthetic-test-password', '203.0.113.10')
        self.assertIsNone(token)
        self.assertTrue(locked)
        # A different address (the owner) can still sign in.
        token, locked = app.check_login(
            'owner@example.invalid', 'synthetic-test-password', '198.51.100.20')
        self.assertTrue(token)
        self.assertFalse(locked)

    def test_wrong_credentials_are_not_reported_as_locked(self):
        token, locked = self.fail('203.0.113.30')
        self.assertIsNone(token)
        self.assertFalse(locked)

    def test_successful_login_clears_that_ip_failures(self):
        self.fail('203.0.113.40', app.LOGIN_FAILURE_LIMIT - 1)
        token, locked = app.check_login(
            'owner@example.invalid', 'synthetic-test-password', '203.0.113.40')
        self.assertTrue(token)
        self.assertFalse(locked)
        self.assertNotIn('203.0.113.40', app.FAILURES)
        # The failure budget starts fresh after the successful login.
        token, locked = self.fail('203.0.113.40')
        self.assertIsNone(token)
        self.assertFalse(locked)

    def test_client_ip_prefers_first_forwarded_entry(self):
        headers = {'X-Forwarded-For': '203.0.113.50, 10.0.0.1'}
        self.assertEqual(app.client_ip(headers, ('10.0.0.1', 1234)), '203.0.113.50')

    def test_client_ip_falls_back_on_invalid_forwarded_header(self):
        headers = {'X-Forwarded-For': 'not-an-ip'}
        self.assertEqual(app.client_ip(headers, ('198.51.100.60', 1234)), '198.51.100.60')
        self.assertEqual(app.client_ip({}, ('198.51.100.60', 1234)), '198.51.100.60')


if __name__ == '__main__':
    unittest.main()
