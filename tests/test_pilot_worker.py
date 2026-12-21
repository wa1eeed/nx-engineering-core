import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import nx_pilot_worker as worker

ENV=dict(NX_EXECUTOR_PROJECTS='{"pilot":"example/pilot"}',NX_WORKER_FAMILY='codex',
         NX_EXPECTED_OFFICE_REVISION='a'*40,NX_MCP_ENDPOINT='https://staging.example/mcp',NX_MCP_TOKEN='test-only')
class PilotWorkerTests(unittest.TestCase):
    def test_one_disposable_project_only(self):
        with patch.dict(os.environ,ENV):
            self.assertEqual(worker.settings(os.environ)[:3],('pilot','example/pilot','codex'))
            with patch.dict(os.environ,{'NX_EXECUTOR_PROJECTS':'{"pilot":"example/pilot","other":"example/other"}'}):
                with self.assertRaises(ValueError): worker.settings(os.environ)
    @patch('nx_pilot_worker.os.geteuid',return_value=1234)
    @patch('nx_pilot_worker.subprocess.run')
    @patch('nx_pilot_worker.os.execv')
    @patch('nx_pilot_worker.Client')
    def test_check_only_never_polls(self,client,execv,run,uid):
        client.return_value.call.return_value=dict(ready=True,project='pilot',repo='example/pilot',family='codex',revision='a'*40,flow='documentation')
        with patch.dict(os.environ,ENV):
            worker.start(True)
        client.return_value.call.assert_called_once_with('nx_worker_preflight',dict(project='pilot',repo='example/pilot',family='codex',revision='a'*40))
        execv.assert_not_called()
        self.assertNotIn('NX_MCP_TOKEN',run.call_args.kwargs['env'])
    @patch('nx_pilot_worker.os.geteuid',return_value=1234)
    @patch('nx_pilot_worker.subprocess.run')
    @patch('nx_pilot_worker.Client')
    def test_wrong_revision_stops_before_local_provider(self,client,run,uid):
        client.return_value.call.return_value=dict(ready=True,project='pilot',repo='example/pilot',family='codex',revision='b'*40,flow='documentation')
        with patch.dict(os.environ,ENV):
            with self.assertRaises(ValueError): worker.start(True)
        run.assert_not_called()
