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


    def test_expert_performance_from_journal(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(app,'DB',folder+'/db'):
            app.init()
            app.write(dict(mode='manual',project='ibp',expert='qa-engineer',title='فحص'))
            app.write(dict(mode='manual',project='ibp',expert='qa-engineer',title='مراجعة'))
            rows=app.latest_rows(app.connect())
            task=[r for r in rows if r['title']=='فحص'][0]
            app.write(dict(task=task['task'],seq=task['seq'],state='review',note='جاهز'))
            app.write(dict(task=task['task'],seq=task['seq']+1,state='done',note='اعتمد'))
            perf={x['expert']:x for x in app.experts()}
            qa=perf['qa-engineer']
            self.assertEqual((qa['tasks_total'],qa['done'],qa['open'],qa['events']),(2,1,1,4))
            self.assertEqual(qa['presence'],'assigned')
            self.assertIsNotNone(qa['avg_cycle_ms'])
            self.assertEqual(qa['projects'],['ibp'])

    def test_learning_review_all_and_legacy_backfill(self):
        # D69: legacy incomplete proposals are approvable; approve-all decides
        # every proposed item exactly once and leaves decided items decided.
        import json as _json
        with tempfile.TemporaryDirectory() as folder, patch.object(app,'DB',folder+'/db'):
            app.init()
            db=app.connect()
            for i in range(3):
                item=dict(id=f'legacy-{i}',task='t',pipeline='p',project='nx-core',
                          expert='qa-engineer',kind='standard',scope='global',
                          title=f'معيار {i}',summary=f'ملخص واضح {i}',source='دليل فعلي',
                          status='proposed',stamp=i)
                db.execute('INSERT INTO learning VALUES(?,?)',(item['id'],_json.dumps(item)))
            db.commit(); db.close()
            items=app.learning_items(app.connect())
            for item in items:
                for key in ('owner_summary','why','where','acceptance_effect','evidence'):
                    self.assertTrue(item[key].strip(), key)
            out=app.review_learning(dict(all=True,status='accepted-for-pr'))
            self.assertEqual(out['count'],3)
            self.assertTrue(all(x['status']=='accepted-for-pr'
                                for x in app.learning_items(app.connect())))
            self.assertEqual(app.review_learning(dict(all=True,status='accepted-for-pr'))['count'],0)

    def test_orchestration_pipeline(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(app,'DB',folder+'/db'):
            app.init()
            row=app.write(dict(mode='orchestrate',project='ibp',expert='technical-lead',
                               title='ميزة تجديد',profile='ibp',flow='office',note='طلب خدمة'))
            rows=[r for r in app.latest_rows(app.connect()) if r.get('pipeline')==row['pipeline']]
            self.assertGreater(len(rows),3)
            stage0=[r for r in rows if r['stage']==0]
            self.assertTrue(all(r['state']=='open' for r in stage0))
            self.assertTrue(all(r['state']=='waiting' for r in rows if r['stage']>0))
            for r in stage0:
                app.write(dict(task=r['task'],seq=r['seq'],state='review',note='جاهز'))
                app.write(dict(task=r['task'],seq=r['seq']+1,state='done',note='اعتمد'))
            rows=[r for r in app.latest_rows(app.connect()) if r.get('pipeline')==row['pipeline']]
            self.assertTrue(all(r['state']=='open' for r in rows if r['stage']==1))

    def test_mcp_provider_tokens(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(app,'DB',folder+'/db'):
            app.init()
            out=app.save_mcp_provider(dict(name='Muse',scopes='write'))
            token=out['created']['token']
            self.assertTrue(token.startswith('nxmcp_'))
            self.assertEqual(app.mcp_authorize('Bearer '+token),['read','write'])
            self.assertIsNone(app.mcp_authorize('Bearer wrong'))
            listed=app.mcp_providers()
            self.assertEqual(listed[0]['name'],'Muse')
            self.assertNotIn('token',listed[0])
            app.save_mcp_provider(dict(action='remove',id=listed[0]['id']))
            self.assertIsNone(app.mcp_authorize('Bearer '+token))

    def test_config_links_repos_and_mcp(self):
        spec = {'demo': dict(profile='generic', repo='wa1eeed/demo', auto=False)}
        with patch.dict(app.PROJECTS, spec, clear=True):
            cfg = app.config()
            self.assertEqual(cfg['projects']['demo']['repo_url'], 'https://github.com/wa1eeed/demo')
            self.assertEqual(cfg['core_url'], 'https://github.com/wa1eeed/nx-engineering-core')
            self.assertEqual(cfg['mcp']['transport'], 'http')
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
