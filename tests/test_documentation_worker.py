import subprocess
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from nx_documentation_worker import allowed, changed_files

class DocumentationWorkerTests(unittest.TestCase):
    def test_scope(self):
        for name in ('README.md','CHANGELOG.md','docs/architecture.md','docs/folder/a b.md'):
            self.assertTrue(allowed(name))
        for name in ('src/app.py','.github/workflows/y.md','docs/../README.md','docs/.env.md','docs/link.png','/docs/a.md'):
            self.assertFalse(allowed(name))
    def test_real_git_guard(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            def git(*args): subprocess.run(['git',*args],cwd=p,check=True,capture_output=True)
            git('init'); (p/'README.md').write_text('Hello')
            git('add','README.md');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-m','init')
            (p/'README.md').write_text('Improved')
            self.assertEqual(changed_files(p),['README.md'])
            (p/'src.py').write_text('unapproved')
            with self.assertRaises(ValueError): changed_files(p)
            (p/'src.py').unlink()
            git('add','README.md')
            with self.assertRaises(ValueError): changed_files(p)
