import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from nx_team import team, plan
from nx_catalog import resolve,load_catalog

class TeamTests(unittest.TestCase):
    def test_profiles(self):
        for profile in load_catalog()[0]:
            self.assertEqual(len(team(resolve(profile))['experts']),21)
            for task in ('journey','transaction','release','mcp','government-integration', 'office', 'landing', 'enterprise', 'mobile'):
                self.assertEqual(plan(profile,task)['execution'],'plan-only')

    def test_ibp_renewal_flow(self):
        route=plan('ibp','journey')
        self.assertIn('nx-insurance-workflows',route['skills'])
        self.assertIn('ui-ux-designer',route['stages'][1])
        self.assertIn('code-reviewer',route['stages'][-1])

    def test_ibp_transaction_review(self):
        route=plan('ibp','transaction')['stages']
        self.assertTrue({'database-engineer','cybersecurity-engineer'}<=set(route[1]))
        self.assertLess(route.index(['backend-engineer']),route.index(['qa-engineer','code-reviewer']))

    def test_government_handoff(self):
        stages = plan("ibp", "government-integration")["stages"]
        for stage in (stages[0], stages[-1]):
            self.assertIn("government-integration-specialist", stage)
        self.assertTrue({"cybersecurity-engineer", "qa-engineer"} <= set(stages[2]))

class MonitorTests(unittest.TestCase):
    def test_change(self):
        from nx_monitor import report
        rows=list(report(lambda repo:'0'*40))
        self.assertTrue(all(r['state']=='review' and r['experts'] and r['diff'] for r in rows))

    def test_outage(self):
        from nx_monitor import report
        def offline(repo):
            raise TimeoutError()
        self.assertTrue(all(r['state']=='unknown' for r in report(offline)))
