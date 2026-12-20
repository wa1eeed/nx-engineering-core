import json
import unittest
from pathlib import Path
from scripts.docs_check import gaps

class DocsTests(unittest.TestCase):
    def test_example(self):
        root=Path(__file__).resolve().parents[1]/'documentation-kit/docs/api'
        spec,collection,env=[json.loads((root/n).read_text()) for n in ('openapi.json','lookup.postman_collection.json','sandbox.postman_environment.json')]
        values={x['key']:x['value'] for x in env['values']}
        self.assertEqual(values['token'],'')
        self.assertEqual(values['baseUrl'],'https://example.invalid')
        item=collection['item'][0]
        url=item['request']['url']
        for key,value in values.items():
            url=url.replace('{{'+key+'}}',value)
        path=next(iter(spec['paths']))
        op=spec['paths'][path][item['request']['method'].lower()]
        self.assertEqual(url,spec['servers'][0]['url']+path.format(**values))
        self.assertEqual(item['name'],op['operationId'])
        self.assertEqual(json.loads(item['response'][0]['body']),op['responses']['200']['content']['application/json']['example'])

    def test_impact(self):
        self.assertIn('API contract',gaps(['apps/orders.controller.ts']))
        self.assertIn('database guide',gaps(['migrations/new.sql']))
        self.assertFalse(gaps(['apps/orders.controller.ts','api/openapi.json','README.md']))

    def test_routes(self):
        root=Path(__file__).resolve().parents[1]
        for flow,stages in json.loads((root/'registry/workflows.json').read_text()).items():
            if flow=='project-intelligence':
                self.assertEqual(stages,[['technical-lead']]) # read-only, private context; no product changes
                continue
            self.assertLess(stages.index(['documentation-engineer']),next(i for i,x in enumerate(stages) if 'code-reviewer' in x))
