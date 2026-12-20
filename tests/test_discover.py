import unittest
from scripts.nx_discover import inspect

class DiscoveryTests(unittest.TestCase):
    def test_empty(self):
        self.assertTrue(all(c['state']=='unknown' for c in inspect([], 'a')['controls']))

    def test_no_automatic_pass(self):
        rows = inspect(['DESIGN.md','button.stories.tsx','.github/workflows/check.yml'], 'b')
        self.assertEqual(rows['revision'], 'b')
        self.assertEqual([r['control'] for r in rows['controls'] if r['state']=='candidate'],
                         ['design','component-examples','automation'])
        self.assertFalse(any(c['state']=='accepted' for c in rows['controls']))
