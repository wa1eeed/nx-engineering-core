import sqlite3
import unittest
from scripts.nx_console import catalog
from scripts import nx_expert_guides as g


class ExpertGuideTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        g.init(self.db)
        self.roles={r['id']:r for r in catalog()['roles']}
        self.role=self.roles['ui-ux-designer']

    def proposal(self):
        return dict(action='create',expert=self.role['id'],base_hash=self.role['guide_hash'],
                    base_policy_hash=self.role['policy_hash'],english=self.role['guide']+'\nFixture improvement',
                    arabic=self.role['guide_ar']+'\nتحسين تجريبي',reason='Fixture reason')

    def test_bilingual_catalog_bound_to_revision(self):
        self.assertEqual(len(self.roles),21)
        self.assertTrue(all(r['translation_current'] and r['guide_ar'] and r['policy_ar'] for r in self.roles.values()))
        self.assertFalse(g.enrich(self.role,'changed',g.load_guides(),g.global_policy())['translation_current'])

    def test_draft_no_activation_and_explicit_approval(self):
        x=g.change(self.db,self.proposal(),self.roles)
        self.assertEqual(x['status'],'draft')
        self.assertEqual(g.items(self.db,accepted_only=True),[])
        with self.assertRaises(ValueError):
            g.change(self.db,dict(action='accept',id=x['id'],confirmed=False),self.roles)
        y=g.change(self.db,dict(action='accept',id=x['id'],confirmed=True),self.roles)
        self.assertEqual(y['status'],'accepted-for-pr')
        self.assertEqual(g.items(self.db,accepted_only=True),[y])
        self.assertNotIn('Fixture improvement',catalog()['roles'][3]['guide'])
        with self.assertRaises(ValueError):
            g.change(self.db,dict(action='dismiss',id=x['id']),self.roles)

    def test_stale_and_invalid(self):
        for changes in (dict(base_hash='stale'),dict(arabic='English'),dict(reason=''),dict(base_policy_hash='stale')):
            with self.assertRaises(ValueError):
                g.change(self.db,dict(self.proposal(),**changes),self.roles)
        x=g.change(self.db,self.proposal(),self.roles)
        self.roles[self.role['id']]=dict(self.role,guide_hash='new')
        with self.assertRaises(ValueError):
            g.change(self.db,dict(action='accept',id=x['id'],confirmed=True),self.roles)
        self.assertEqual(g.change(self.db,dict(action='dismiss',id=x['id']),self.roles)['status'],'dismissed')
