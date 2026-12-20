import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from nx_mcp_runner import Client, execute


class Fixture:
    def __init__(self):
        self.calls=[]
    def call(self,name,data):
        self.calls.append((name,data))
        return data


class RunnerTests(unittest.TestCase):
    def test_adapter_contract(self):
        client=Fixture()
        brief=dict(task=dict(task='fixture',claim_id='claim',seq=3))
        cmd=[sys.executable,'-c','import json,sys,os; assert "NX_MCP_TOKEN" not in os.environ; p=json.load(sys.stdin); print(json.dumps({"state":"done","evidence":p["task"]["task"],"design_review":{"selection_reason":"fixture"}}))']
        with patch.dict('os.environ',{'NX_MCP_TOKEN':'fixture-only'}):
            self.assertEqual(execute(client,brief,cmd)['evidence'],'fixture')
        self.assertEqual(client.calls[0][0],'nx_work_finish')
        self.assertEqual(client.calls[0][1]['design_review']['selection_reason'],'fixture')

    def test_no_reexecute_resumed_claim(self):
        with self.assertRaises(RuntimeError):
            execute(Fixture(),dict(task={},resumed=True),[sys.executable,'-c','raise AssertionError'])

    def test_url_restrictions(self):
        for url in ('http://example.com/mcp','https://user:pass@example.com/mcp','https://example.com/mcp?secret=a'):
            with self.assertRaises(ValueError):
                Client(url,'fixture')
