import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_admin as admin

ROOT = Path(__file__).resolve().parents[1]
BASE = 'a' * 40


class AdminTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        (self.root / 'registry').mkdir()
        (self.root / 'roles').mkdir()
        (self.root / 'skills').mkdir()
        for name in ('experts.json', 'skills.json'):
            shutil.copy(ROOT / 'registry' / name, self.root / 'registry' / name)

    def tearDown(self):
        self.folder.cleanup()

    def test_new_expert_proposal_preview(self):
        proposal = dict(kind='expert', id='data-engineer', title='Data Engineer', version='0.1.0',
                        skills=['nx-task-planning'],
                        evaluation=dict(scenario='Pipeline duplicates rows', criterion='idempotent loads'),
                        guide='---\nname: data-engineer\ndescription: Data pipelines\n---\nDesign idempotent pipelines.')
        validated = admin.validate(proposal, BASE, self.root)
        result = admin.preview(validated, self.root)
        self.assertTrue(result['is_new'])
        self.assertIn('roles/data-engineer.md', result['files'])
        self.assertIn('data-engineer', result['diff'])
        self.assertFalse(result['direct_main_write'])

    def test_noop_and_missing_version_bump_rejected(self):
        current = json.loads((self.root / 'registry/experts.json').read_text())['experts'][0]
        proposal = dict(kind='expert', **{k: current[k] for k in
                        ('id', 'title', 'version', 'skills', 'resources', 'evaluation')})
        with self.assertRaises(ValueError):
            admin.validate(proposal, BASE, self.root)
        proposal['title'] = 'Changed Title'
        with self.assertRaises(ValueError):  # same version
            admin.validate(proposal, BASE, self.root)

    def test_secret_and_unregistered_skill_rejected(self):
        proposal = dict(kind='expert', id='x-engineer', title='api_key=abc123', version='0.1.0',
                        skills=[], evaluation=dict(scenario='s', criterion='c'),
                        guide='---\nname: x-engineer\n---\nGuide')
        with self.assertRaises(ValueError):
            admin.validate(proposal, BASE, self.root)
        proposal['title'] = 'X Engineer'
        proposal['skills'] = ['not-registered']
        with self.assertRaises(ValueError):
            admin.validate(proposal, BASE, self.root)

    def test_experimental_promotion_needs_owner_approval(self):
        skills = json.loads((self.root / 'registry/skills.json').read_text())['skills']
        experimental = next((s for s in skills if s['scope'] == 'experimental'), None)
        if not experimental:
            self.skipTest('no experimental skill registered')
        proposal = dict(experimental, kind='skill', scope='global', status='active', version='9.9.9')
        with self.assertRaises(ValueError):
            admin.validate(proposal, BASE, self.root)
        proposal['owner_approval'] = 'owner-decision-2026-12-20'
        (self.root / 'skills' / experimental['id']).mkdir(parents=True)
        (self.root / 'skills' / experimental['id'] / 'SKILL.md').write_text('# skill')
        self.assertEqual(admin.validate(proposal, BASE, self.root)['id'], experimental['id'])


if __name__ == '__main__':
    unittest.main()
