"""Exercise actual local Git objects and receipts; provider responses are fixtures."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import nx_documentation_worker as worker
from nx_native_scope import code_allowed, worker_flows
from nx_engineering_evidence import validate_report

ENV={'NX_EXECUTOR_PROJECTS':'{"core":"example/core"}',
     'NX_WORKER_FLOWS':'["documentation","engineering"]',
     'NX_EXECUTOR_CODE_ROOTS':'{"core":["src","tests"]}'}

class NativeWorkerTests(unittest.TestCase):
    def test_scope_requires_explicit_safe_roots(self):
        self.assertEqual(worker_flows(ENV,'core'),('documentation','engineering'))
        for path in ('src/lib.py','tests/test_a.py','src/a/b.ts'):
            self.assertTrue(code_allowed(path,('src','tests')))
        for path in ('srcx/lib.py','src/../a.py','src/.env.json','src/package.json','src/deploy/config.yaml','src/credentials.json','src/AGENTS.md','.github/workflows/a.yml','src/link.png'):
            self.assertFalse(code_allowed(path,('src','tests')),path)
        with self.assertRaises(ValueError): worker_flows(dict(ENV,NX_EXECUTOR_CODE_ROOTS='{}'),'core')
        with self.assertRaises(ValueError): worker_flows(dict(ENV,NX_WORKER_FLOWS='["office"]'),'core')
    def test_real_git_branch_and_guard(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,ENV):
            p=Path(d); origin=p/'upstream'; origin.mkdir()
            def git(*args,cwd=origin):
                return subprocess.check_output(['git',*args],cwd=cwd,text=True,stderr=subprocess.DEVNULL).strip()
            git('init','-b','main')
            (origin/'src').mkdir(); (origin/'src/a.py').write_text('value = 1\n')
            git('add','.'); git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-m','initial')
            sha=git('rev-parse','HEAD')
            pipeline='11111111-1111-1111-1111-111111111111'
            brief={'target':{'repo':'example/core'},'checks':[],'rendered_artifact_required':False,'deployment_required':False}
            packet=dict(task=dict(project='core',repo='example/core',flow='engineering',expert='backend-engineer',quality_version=1,pipeline=pipeline),quality_access='write',quality_candidate=sha,acceptance_brief=brief)
            def edit(family,prompt,checkout,root,write):
                self.assertTrue(write); self.assertIn('approved roots ["src", "tests"]',prompt)
                (checkout/'src/a.py').write_text('value = 2\n')
                return dict(state='done',evidence='Fixture only',acceptance=dict(repository='example/core',revision=sha,context_status='matched',surface='src/a.py',checks=[]))
            with patch.object(worker,'url',return_value=str(origin)), patch.object(worker,'model',side_effect=edit),patch.object(worker,'gh',return_value='[]') as gh:
                result=worker.run('codex',packet)
                self.assertEqual(result['change_set']['changed_paths'],['src/a.py'])
                self.assertEqual(git('rev-parse','main'),sha)
                self.assertEqual(git('rev-parse','nx/managed/'+pipeline),result['acceptance']['revision'])
                self.assertEqual(git('show','nx/managed/'+pipeline+':src/a.py'),'value = 2')
                self.assertTrue(any(c.args[:2]==('pr','create') for c in gh.call_args_list))
            # An out-of-scope file is blocked before any branch or PR write.
            def forbidden(family,prompt,checkout,root,write):
                result=edit(family,prompt,checkout,root,write)
                (checkout/'src/package.json').write_text('{}')
                return result
            with patch.object(worker,'url',return_value=str(origin)),patch.object(worker,'model',side_effect=forbidden),patch.object(worker,'gh') as gh:
                with self.assertRaises(ValueError): worker.run('codex',packet)
                gh.assert_not_called()
            self.assertEqual(git('rev-parse','main'),sha)
    def test_ci_exact_revision_and_workflow(self):
        info=dict(headSha='a'*40,status='completed',conclusion='success',workflowName='CI',jobs=[dict(name='test',conclusion='success',steps=[dict(name='unit tests',conclusion='success')])])
        with patch.object(worker,'gh',return_value=json.dumps(info)):
            self.assertEqual(worker.ci_details('example/core','a'*40,{'ci_runs':{'CI':12}},Path('.'))[0]['jobs'][0]['steps'][0]['name'],'unit tests')
            with self.assertRaises(ValueError): worker.ci_details('example/core','b'*40,{'ci_runs':{'CI':12}},Path('.'))
    def test_visual_and_cross_repo_block_before_clone(self):
        with patch.dict(os.environ,ENV),patch.object(worker,'git') as git:
            for target,render in (({'repo':'example/core','reuse_source':{'repo':'example/other'}},False),({'repo':'example/core'},True)):
                packet=dict(task=dict(project='core',repo='example/core',flow='engineering',expert='backend-engineer',quality_version=1),quality_access='write',acceptance_brief=dict(target=target,rendered_artifact_required=render))
                self.assertEqual(worker.run('codex',packet)['state'],'blocked')
            git.assert_not_called()
