import copy
import unittest

from scripts.nx_checks import collect, evaluate
from scripts.nx_queue import connect, record_checks, gate, snapshot

SHA = 'a'*40
POLICY = dict(repository='demo/core',project='demo',component='api',event='push',branch='main',
              workflows=[dict(id=10,path='.github/workflows/check.yml',jobs={'tests':'qa-engineer'})])


def fixture(attempt=1, status='success'):
    repo = {'full_name':'demo/core'}
    run = dict(repository=repo, head_repository=repo, head_sha=SHA, head_branch='main',
               event='push', workflow_id=10,path='.github/workflows/check.yml',id=123,
               run_number=42,run_attempt=attempt,status='completed',conclusion=status)
    job = dict(id=456+attempt,run_id=123,head_sha=SHA,name='tests',status='completed',
               run_attempt=attempt,conclusion=status)
    return dict(run=run,jobs=dict(total_count=1,jobs=[job]))


class InventoryTests(unittest.TestCase):
    def test_absent_duplicate_or_skipped(self):
        self.assertEqual(evaluate(POLICY,SHA,[])[0]['signal'],'unknown')
        for status in ('skipped','cancelled','neutral',None):
            self.assertEqual(evaluate(POLICY,SHA,[fixture(status=status)])[0]['signal'],'unknown')
        sample=fixture()
        sample['jobs']['jobs'][0]['name']='other'
        self.assertEqual(evaluate(POLICY,SHA,[sample])[0]['signal'],'unknown')
        sample['jobs']['total_count']=2
        self.assertRaises(ValueError,evaluate,POLICY,SHA,[sample])
        sample['jobs']['jobs'].append(dict(sample['jobs']['jobs'][0],id=1))
        self.assertRaises(ValueError,evaluate,POLICY,SHA,[sample])

    def test_mismatch(self):
        for field,value in [('head_sha','b'*40),('head_branch','test'),('event','schedule'),
                            ('workflow_id',11),('head_repository',{'full_name':'fork/repo'})]:
            sample=fixture()
            sample['run'][field]=value
            self.assertRaises(ValueError,evaluate,POLICY,SHA,[sample])
        sample=fixture()
        sample['jobs']['jobs'][0]['run_attempt']=10
        self.assertRaises(ValueError,evaluate,POLICY,SHA,[sample])

    def test_stable_identity_and_replay(self):
        db=connect(':memory:')
        self.addCleanup(db.close)
        def save(bundle):
            return record_checks(db,'demo','api',SHA,POLICY,evaluate(POLICY,SHA,[bundle]))
        failed=fixture(status='failure')
        passed=fixture(2)
        self.assertEqual(save(failed),1)
        self.assertEqual(save(failed),0)
        self.assertIn('check/10/tests',gate(snapshot(db,'demo','api'),SHA,POLICY))
        self.assertEqual(save(passed),1)
        self.assertRaises(ValueError,save,failed)
        history=snapshot(db,'demo','api')
        self.assertEqual(len(history),2)
        self.assertNotIn('check/10/tests',gate(history,SHA,POLICY))
        self.assertIn('check/10/tests',gate(history,'b'*40,POLICY))
        policy=copy.deepcopy(POLICY)
        policy['workflows'][0]['jobs']['audit']='qa-engineer'
        self.assertIn('check/10/audit',gate(history,SHA,policy))

    def test_collect_latest(self):
        data=fixture(2)
        def fetch(path):
            if 'attempts' in path:
                self.assertIn('/attempts/2/',path)
                return data['jobs']
            return dict(total_count=2,workflow_runs=[data['run'],fixture()['run']])
        self.assertEqual(collect(POLICY,SHA,fetch)[0]['attempt'],2)
        self.assertRaises(ValueError,collect,POLICY,SHA,lambda path:dict(total_count=101,workflow_runs=[]))
