import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_docs


class DocsValidationTests(unittest.TestCase):
    def test_repository_handoff_contract(self):
        result = nx_docs.check()
        self.assertTrue(result['ok'], result['problems'])
        self.assertEqual(result['queue_items'], 25)
        self.assertGreaterEqual(result['decisions'], 33)


if __name__ == '__main__':
    unittest.main()
