import sqlite3
import unittest
from scripts.nx_console import catalog, ROOT


class ConsoleTests(unittest.TestCase):
    def test_queue_and_catalog(self):
        data = catalog()
        ids = {role['id'] for role in data['roles']}
        self.assertEqual(len(data['plan']), 25)
        self.assertEqual(len({r[0] for r in data['plan']}), len(data['plan']))
        for code, title, status, owner, evidence in data['plan']:
            self.assertIn(status, ('Ready', 'Partial', 'Planned'))
            self.assertIn(owner, ids)
            self.assertTrue(title and evidence and code.startswith('NX'))
        self.assertTrue(all(role['guide'] for role in data['roles']))

    def test_owner_and_revision_keys(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript((ROOT/'console/events.sql').read_text())
        def write(owner, seq, state):
            db.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?)',
                       (owner,'task',seq,'demo','qa-engineer','fixture',state,'proof',seq))
        write('a',1,'open')
        write('b',1,'blocked')
        write('a',2,'review')
        self.assertRaises(sqlite3.IntegrityError,write,'a',2,'done')
        self.assertEqual(db.execute("SELECT state FROM events WHERE owner='a' ORDER BY seq DESC").fetchall(),
                         [('review',),('open',)])
