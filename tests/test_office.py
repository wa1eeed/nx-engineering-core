import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import nx_office as app
from nx_assess import assess


class OfficeTests(unittest.TestCase):
    def test_health_reports_deployed_revision(self):
        with patch.dict(os.environ, NX_REVISION='F4867428008FF527398D84FF58A27E0A8BC3B7BE'):
            self.assertEqual(app.health()['revision'], 'f4867428008ff527398d84ff58a27e0a8bc3b7be')
            self.assertTrue(app.health()['ok'])
            self.assertTrue(app.health()['version'])
        with patch.dict(os.environ, NX_REVISION='not a revision; rm -rf'):
            self.assertEqual(app.health()['revision'], 'unknown')
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop('NX_REVISION', None)
            self.assertEqual(app.health()['revision'], 'unknown')


    def test_config_links_repos_and_mcp(self):
        spec = {'demo': dict(profile='generic', repo='wa1eeed/demo', auto=False)}
        with patch.dict(app.PROJECTS, spec, clear=True):
            cfg = app.config()
            self.assertEqual(cfg['projects']['demo']['repo_url'], 'https://github.com/wa1eeed/demo')
            self.assertEqual(cfg['core_url'], 'https://github.com/wa1eeed/nx-engineering-core')
            self.assertEqual(cfg['mcp']['transport'], 'stdio')
        with patch.dict(app.PROJECTS, {'demo': dict(profile='generic', repo='../evil')}, clear=True):
            self.assertRaises(ValueError, app.config)

    def test_console_project_settings(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(app,'DB',folder+'/db'):
            app.init()
            cfg = app.save_project(dict(id='ibp', profile='ibp',
                                        repo='https://github.com/wa1eeed/nx-ibp.git'))
            self.assertEqual(cfg['projects']['ibp']['repo'], 'wa1eeed/nx-ibp')
            self.assertEqual(cfg['projects']['ibp']['source'], 'console')
            self.assertRaises(ValueError, app.save_project,
                              dict(id='Bad Id', profile='ibp', repo=''))
            self.assertRaises(ValueError, app.save_project,
                              dict(id='x', profile='ibp', repo='../evil'))
            cfg = app.save_project(dict(id='ibp', profile='ibp', action='remove'))
            self.assertNotIn('ibp', cfg['projects'])

    def test_project_scan_followups(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(app,'DB',folder+'/db'):
            app.init()
            with app.connect() as db:
                report=assess({},'a'*40)
                self.assertEqual(app.record_scan(db,'demo',report),9)
                self.assertEqual(app.record_scan(db,'demo',report),0)
                self.assertEqual(app.record_scan(db,'other',report),9)
            app.init()
            with app.connect() as db:
                self.assertEqual(len(app.latest_rows(db)),18)

    def test_consent(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(app,'DB',folder+'/db'):
            app.init()
            spec={'test':dict(url='https://example.invalid',model='dummy',secret='NX_KEY_TEST')}
            with patch.dict(app.PROVIDERS,spec),patch.dict(os.environ,NX_KEY_TEST='placeholder'):
                self.assertNotIn('placeholder',str(app.config()))
                data=dict(project='demo',mode='provider',expert='qa-engineer',title='test',provider='test')
                self.assertRaises(ValueError,app.write,data)
                self.assertRaises(ValueError,app.write,dict(data,mode='scan',project='../other'))
