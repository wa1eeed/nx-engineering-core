import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_eval as evaluation


class EvalTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.db = self.folder.name + '/eval.sqlite'

    def tearDown(self):
        self.folder.cleanup()

    def test_blind_assign_submit_score_report(self):
        brief = evaluation.assign('technical-lead', 'claude-code', db_path=self.db)
        self.assertNotIn('provider', brief)
        self.assertTrue(brief['scenario'])
        evaluation.submit(brief['case_id'], 'Split ownership, order the changes.', db_path=self.db)
        with self.assertRaises(ValueError):  # duplicate submit
            evaluation.submit(brief['case_id'], 'again', db_path=self.db)
        with self.assertRaises(ValueError):  # self-review denied
            evaluation.score(brief['case_id'], 'claude-code', True, 0, 0.9, db_path=self.db)
        evaluation.score(brief['case_id'], 'owner', True, 1, 0.8, db_path=self.db)
        report = evaluation.report(db_path=self.db)
        self.assertEqual(report['scored'][0]['runs'], 1)
        self.assertEqual(report['scored'][0]['first_pass_rate'], 1.0)
        self.assertEqual(report['pending'], 0)

    def test_unknown_expert_and_bounds(self):
        with self.assertRaises(ValueError):
            evaluation.assign('nope', 'codex', db_path=self.db)
        brief = evaluation.assign('qa-engineer', 'codex', db_path=self.db)
        evaluation.submit(brief['case_id'], 'output', db_path=self.db)
        with self.assertRaises(ValueError):
            evaluation.score(brief['case_id'], 'owner', True, 0, 1.5, db_path=self.db)


if __name__ == '__main__':
    unittest.main()
