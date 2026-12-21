import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import nx_codex_intake as adapter


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'NX_EXECUTOR_PROJECTS':'{"fixture":"org/fixture"}',
                                       'NX_MCP_TOKEN':'secret','OPENAI_API_KEY':'secret'})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.packet=dict(task=dict(project='fixture',repo='org/fixture',expert='technical-lead',flow='project-intelligence'),
                         acceptance_brief=dict(target=dict(repo='org/fixture')))
        self.revision='a'*40

    def test_preflight_requires_subscription_and_allowlist(self):
        with patch.object(adapter.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout='Logged in using an API key',stderr='')):
            with self.assertRaises(ValueError): adapter.preflight(['fixture'])
        with self.assertRaises(ValueError): adapter.preflight(['other'])
        self.assertNotIn('NX_MCP_TOKEN',adapter.safe_env())
        self.assertNotIn('OPENAI_API_KEY',adapter.safe_env())
        with patch.object(adapter.subprocess,'run',return_value=SimpleNamespace(returncode=0,stdout='Logged in using ChatGPT',stderr='')),patch.object(adapter,'git') as git:
            adapter.preflight(['fixture'])
            git.assert_called_once_with('ls-remote','--exit-code','https://github.com/org/fixture.git','HEAD')

    def test_scope_before_clone(self):
        for changes in ({'flow':'engineering'},{'repo':'org/wrong'},{'expert':'frontend-engineer'}):
            with patch.object(adapter,'git') as git:
                with self.assertRaises(ValueError): adapter.inspect(dict(self.packet,task=dict(self.packet['task'],**changes)))
                git.assert_not_called()

    def test_adapter_fixture(self):
        def git(*args,cwd=None):
            if args[0]=='clone':
                path=Path(args[-1]);path.mkdir();(path/'README.md').write_text('fixture')
            elif args[0]=='rev-parse': return self.revision
            return ''
        def codex(args,**kw):
            self.assertIn('read-only',args)
            self.assertIn('--ignore-user-config',args)
            self.assertEqual(args[args.index('--ask-for-approval')+1],'never')
            self.assertNotIn('NX_MCP_TOKEN',kw['env'])
            result=dict(state='done',evidence='fake fixture',acceptance=dict(revision=self.revision),
                        project_context=dict(repository='org/fixture',revision=self.revision,
                            sections={'architecture':dict(state='observed',paths=['README.md'])}))
            Path(args[args.index('--output-last-message')+1]).write_text(json.dumps(result))
            return SimpleNamespace(returncode=0)
        with patch.object(adapter,'git',side_effect=git),patch.object(adapter.subprocess,'run',side_effect=codex):
            self.assertEqual(adapter.inspect(self.packet)['state'],'done')
