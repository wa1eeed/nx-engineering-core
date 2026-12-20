import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import nx_backup as backup
import nx_office as office


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.source = Path(self.folder.name) / 'office.sqlite'
        with patch.object(office, 'DB', str(self.source)):
            office.init()
            office.write(dict(project='demo', expert='qa-engineer', title='Fixture', mode='manual'))

    def tearDown(self):
        self.folder.cleanup()

    def test_rehearsal_round_trip(self):
        result = backup.rehearse(self.source, Path(self.folder.name) / 'rehearsal')
        self.assertEqual(result['rehearsal'], 'passed')
        self.assertEqual(result['backup']['stats']['journal'], 1)
        mode = os.stat(result['backup']['backup']).st_mode & 0o777
        self.assertEqual(mode, 0o600)

    def test_refuses_overwrite(self):
        destination = Path(self.folder.name) / 'copy.sqlite'
        backup.backup(self.source, destination)
        with self.assertRaises(ValueError):
            backup.backup(self.source, destination)
        with self.assertRaises(ValueError):
            backup.restore(destination, self.source)  # live journal protected


if __name__ == '__main__':
    unittest.main()
