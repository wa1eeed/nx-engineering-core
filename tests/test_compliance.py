import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_compliance as compliance
import nx_office as office

ITEMS = [
    dict(id='cert-a', service='demo', authority='Authority A', evidence_ref='case-1',
         owner='government-integration-specialist', expires='2026-12-10', remind_days=[90, 30, 7]),
    dict(id='cert-b', service='demo', authority='Authority B', evidence_ref='case-2',
         owner='cybersecurity-engineer', expires='2027-01-15', remind_days=[90, 30, 7]),
    dict(id='cert-c', service='demo', authority='Authority C', evidence_ref='case-3',
         owner='technical-lead', expires='2028-01-01', remind_days=[90, 30, 7]),
]


class ComplianceTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.file = Path(self.folder.name) / 'obligations.json'
        self.file.write_text(json.dumps(ITEMS))

    def tearDown(self):
        self.folder.cleanup()

    def test_assess_states(self):
        report = compliance.assess(compliance.load(self.file), date(2026, 12, 20))
        states = {r['id']: r['state'] for r in report['items']}
        self.assertEqual(states, {'cert-a': 'overdue', 'cert-b': 'due-soon', 'cert-c': 'ok'})
        self.assertEqual(report['counts']['overdue'], 1)

    def test_reminders_idempotent(self):
        obligations = compliance.load(self.file)
        with patch.object(office, 'DB', self.folder.name + '/office.sqlite'):
            first = compliance.remind(obligations, date(2026, 12, 20))
            second = compliance.remind(obligations, date(2026, 12, 20))
            self.assertEqual(len(first['reminders']), 2)
            self.assertEqual([r['task'] for r in first['reminders']],
                             [r['task'] for r in second['reminders']])

    def test_validation_rejects_bad_owner_and_duplicates(self):
        bad = [dict(ITEMS[0], owner='nobody')]
        self.file.write_text(json.dumps(bad))
        with self.assertRaises(ValueError):
            compliance.load(self.file)
        self.file.write_text(json.dumps([ITEMS[0], ITEMS[0]]))
        with self.assertRaises(ValueError):
            compliance.load(self.file)


if __name__ == '__main__':
    unittest.main()
