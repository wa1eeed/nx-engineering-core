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
