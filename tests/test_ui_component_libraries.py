import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LIBS=["emilkowalski/sonner","dip/cmdk","guilhermerodz/input-otp","barvian/number-flow","davidjerleke/embla-carousel","clauderic/dnd-kit","gpbl/react-day-picker","react-dropzone/react-dropzone","TanStack/table","floating-ui/floating-ui"]
class UiLibrariesTests(unittest.TestCase):
    def test_all_ten_registered_mit_design_roles(self):
        sources={x['name']:x for x in json.load(open(ROOT/'registry/design-sources.json'))}
        for name in LIBS:
            self.assertIn(name,sources)
            e=sources[name]
            self.assertEqual(e['licenseHint'],'MIT',name)
            self.assertTrue(set(e['roles']) & {'ui-ux-designer','creative-director','design-system-engineer','enterprise-ux'},name)
    def test_caution_flags_preserved(self):
        sources={x['name']:x for x in json.load(open(ROOT/'registry/design-sources.json'))}
        for name in ("dip/cmdk","react-dropzone/react-dropzone"):
            self.assertIn('LIGHT CAUTION',sources[name]['guidance'],name)
    def test_role_instructions_carry_set(self):
        for role in ("ui-ux-designer","creative-director","design-system-engineer"):
            self.assertIn('Owner UI component library set',(ROOT/f'roles/{role}.md').read_text(),role)
if __name__=='__main__': unittest.main()
