import json
import unittest
from scripts.nx_design import ROOT, shortlist, selection_policy, validate_selection


class DesignTests(unittest.TestCase):
    def test_sources(self):
        rows = json.loads((ROOT / "design-sources.json").read_text())
        ids = {r["id"] for r in json.loads((ROOT / "experts.json").read_text())["experts"]}
        self.assertEqual(len(rows), len({r["url"] for r in rows}))
        self.assertGreaterEqual(len(rows), 45)
        for row in rows:
            self.assertTrue(row["roles"] and set(row["roles"]) <= ids)
            self.assertTrue(row["url"].startswith("https://") and row["guidance"])

    def test_routing(self):
        office = shortlist("office", "frontend-engineer")
        self.assertIn("konvajs/konva", {r["name"] for r in office})
        self.assertTrue(all("frontend-engineer" in r["roles"] for r in office))
        self.assertFalse(shortlist("mobile", "backend-engineer"))

    def test_scope_aware_design_selection(self):
        office=selection_policy('office','motion-designer')
        self.assertIn('flohoeller/affectui',{x['name'] for x in office['candidates']})
        mobile=selection_policy('mobile','mobile-ux',[{'flow':'enterprise'}])
        self.assertTrue(all(x['scope']=='mobile' for x in mobile['candidates']))
        self.assertIsNone(selection_policy('database','backend-engineer'))
        self.assertFalse(any(x['status']=='hold' for x in office['candidates']))

    def test_source_use_requires_evidence_and_compatible_status(self):
        policy=selection_policy('office','frontend-engineer')
        report=dict(selection_reason='Preserve design system',project_evidence='Fixture',
                    considered=[dict(source='flohoeller/affectui',decision='applied',reason='Fixture')])
        self.assertRaises(ValueError,validate_selection,policy,report)
        row=report['considered'][0]
        row.update(component='fixture',revision='fixture revision',license='MIT fixture',implementation_evidence='fixture path')
        self.assertEqual(validate_selection(policy,report)['considered'][0]['decision'],'applied')
        row['license']='unknown'
        self.assertRaises(ValueError,validate_selection,policy,report)
        row.update(license='MIT fixture',source='not in scope')
        self.assertRaises(ValueError,validate_selection,policy,report)
        reference=next(x['name'] for x in policy['candidates'] if x['status']=='reference')
        row['source']=reference
        self.assertRaises(ValueError,validate_selection,policy,report)
        row['decision']='reference'
        self.assertEqual(validate_selection(policy,report)['considered'][0],dict(source=reference,decision='reference',reason='Fixture'))

    def test_d71_owner_sources_free_only(self):
        rows = json.loads((ROOT / "design-sources.json").read_text())
        names = {r["name"] for r in rows}
        # Paid-license / premium sources deleted and never re-added (D71).
        for banned in ("scrolltide.co", "horizonx.so", "boardui.com", "mobbin.com",
                       "logotouse.com", "modulify.ai", "iconly.design"):
            self.assertNotIn(banned, names)
        for added in ("transitions.dev", "orbui.dev", "beui.dev", "libraries.dev",
                      "motion-primitives.com", "cult-ui.com", "animate-ui.com",
                      "21st.dev", "nextlevelbuilder/ui-ux-pro-max-skill",
                      "cathrynlavery/diagram-design", "Nutlope/hallmark",
                      "benjitaylor/skills", "penpot/penpot", "lucide-icons/lucide",
                      "floating-ui/floating-ui", "clauderic/dnd-kit",
                      "microsoft/playwright"):
            self.assertIn(added, names)
        self.assertEqual(len(rows), 85)
        self.assertEqual(len(rows), len({r["url"] for r in rows}))
