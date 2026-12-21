import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from nx_worker_setup import config_values, env_file, private_write

class SetupTests(unittest.TestCase):
    def config(self, **extra):
        args=dict(project='core',repo='example/core',family='codex',endpoint='https://example.invalid/mcp',revision='a'*40,flows=['engineering'],roots=['src','tests'],token='nxmcp_'+'x'*48)
        return config_values(**dict(args,**extra))
    def test_scope(self):
        data=self.config()
        self.assertIn('NX_EXECUTOR_PROJECTS=\'{"core":"example/core"}\'',env_file(data))
        self.assertIn('NX_WORKER_FLOWS=\'["engineering"]\'',env_file(data))
        for overrides in (dict(roots=[]),dict(roots=['../src']),dict(endpoint='https://foo:pass@example.invalid/mcp'),dict(endpoint='http://example.invalid/mcp'),dict(token='plain'),dict(flows=['office'])):
            with self.assertRaises(ValueError): self.config(**overrides)
    def test_private_write_no_overwrite_or_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'secret.env'; private_write(p,'original')
            self.assertEqual(stat.S_IMODE(p.stat().st_mode),0o600)
            with self.assertRaises(FileExistsError): private_write(p,'changed')
            self.assertEqual(p.read_text(),'original')
            link=Path(d)/'link'; link.symlink_to(p)
            with self.assertRaises(FileExistsError): private_write(link,'changed')
            self.assertEqual(p.read_text(),'original')
    def test_no_environment_injection(self):
        with self.assertRaises(ValueError): env_file({'KEY':"x'\nNX_OTHER=y"})
