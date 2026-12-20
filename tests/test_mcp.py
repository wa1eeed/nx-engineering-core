import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def session(requests, env_extra=None):
    env = dict(os.environ, NX_DB='/nonexistent/office.sqlite')
    env.update(env_extra or {})
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/nx_mcp.py')],
                          input='\n'.join(json.dumps(r) for r in requests),
                          capture_output=True, text=True, timeout=60, env=env)
    assert proc.returncode == 0, proc.stderr
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


def call(name, arguments=None, request_id=9):
    return dict(jsonrpc='2.0', id=request_id, method='tools/call',
                params=dict(name=name, arguments=arguments or {}))


class McpTests(unittest.TestCase):
    def test_initialize_and_read_only_discovery(self):
        out = session([
            dict(jsonrpc='2.0', id=1, method='initialize', params=dict(protocolVersion='2025-03-26')),
            dict(jsonrpc='2.0', method='notifications/initialized'),
            dict(jsonrpc='2.0', id=2, method='tools/list'),
            dict(jsonrpc='2.0', id=3, method='resources/list'),
            call('nx_status', request_id=4),
            call('nx_release_queue', dict(status='Ready'), request_id=5),
            call('nx_team_plan', dict(profile='generic', workflow='mcp'), request_id=6),
        ])
        self.assertEqual(out[0]['result']['serverInfo']['name'], 'nx-engineering-core')
        names = [t['name'] for t in out[1]['result']['tools']]
        self.assertIn('nx_status', names)
        self.assertNotIn('nx_task_create', names)  # write tool hidden without write scope
        status = out[3]['result']['structuredContent']
        self.assertEqual(status['core_repo'], 'wa1eeed/nx-engineering-core')
        self.assertFalse(status['deployment_authorized'])
        ready = out[4]['result']['structuredContent']['items']
        self.assertTrue(ready and all(i['status'] == 'Ready' for i in ready))
        self.assertEqual(out[5]['result']['structuredContent']['execution'], 'plan-only')

    def test_write_denied_without_scope(self):
        out = session([call('nx_task_create', dict(project='demo', expert='qa-engineer',
                                                   title='x', idempotency_key='key-12345678'))])
        self.assertTrue(out[0]['result']['isError'])
        self.assertIn('write', out[0]['result']['content'][0]['text'])

    def test_write_with_scope_is_idempotent_and_shares_journal(self):
        with tempfile.TemporaryDirectory() as folder:
            db = folder + '/office.sqlite'
            args = dict(project='demo', expert='qa-engineer', title='MCP fixture',
                        idempotency_key='fixture-key-0001')
            out = session([call('nx_task_create', args, 1), call('nx_task_create', args, 2),
                           call('nx_tasks', dict(limit=5), 3)],
                          dict(NX_DB=db, NX_MCP_SCOPES='read,write'))
            first = out[0]['result']['structuredContent']
            replay = out[1]['result']['structuredContent']
            self.assertEqual(first['task'], replay['task'])
            self.assertEqual(first['state'], 'open')
            tasks = out[2]['result']['structuredContent']['tasks']
            self.assertEqual(len(tasks), 1)

    def test_unknown_method_and_resource(self):
        out = session([
            dict(jsonrpc='2.0', id=1, method='nope/nope'),
            dict(jsonrpc='2.0', id=2, method='resources/read', params=dict(uri='nx://secret')),
            dict(jsonrpc='2.0', id=3, method='resources/read', params=dict(uri='nx://release-queue')),
        ])
        self.assertEqual(out[0]['error']['code'], -32601)
        self.assertIn('error', out[1])
        self.assertIn('NX01', out[2]['result']['contents'][0]['text'])


if __name__ == '__main__':
    unittest.main()
