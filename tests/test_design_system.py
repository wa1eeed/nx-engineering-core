"""Design-system verification for the owner console (NX17, D31).

Static, deterministic checks against standards/design-system.md: Arabic RTL
shell, Tajawal-first font stack, visible focus, reduced motion, narrow-width
layout, and WCAG contrast for the core text/background pairs actually used.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / 'console/app/globals.css').read_text()
PAGE = (ROOT / 'console/app/page.tsx').read_text()


def luminance(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(foreground, background):
    high, low = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (high + 0.05) / (low + 0.05)


class DesignSystemTests(unittest.TestCase):
    def test_arabic_rtl_shells(self):
        for name in ('console/vps/index.html', 'console/vps/login.html'):
            html = (ROOT / name).read_text()
            self.assertIn('lang="ar"', html, name)
            self.assertIn('dir="rtl"', html, name)
            self.assertIn('width=device-width', html, name)

    def test_font_focus_motion_and_narrow_layout(self):
        self.assertIn('Tajawal', CSS)
        self.assertIn(':focus-visible', CSS)
        self.assertIn('prefers-reduced-motion', CSS)
        self.assertIn('transform:none', CSS)
        self.assertIn('@media(max-width:700px)', CSS)

    def test_core_contrast_pairs(self):
        # Body text on page background, sidebar text, primary button, alert text.
        pairs = [('#0A1A2F', '#F4F6FA'), ('#ffffff', '#144272'), ('#ffffff', '#0B2545'),
                 ('#DCE9FA', '#0B2545'), ('#144272', '#ffffff'), ('#0B2545', '#E8EEF6'),
                 ('#ad3925', '#ffebe9'), ('#007253', '#dcf8ed'), ('#91570b', '#fff2db')]
        for foreground, background in pairs:
            self.assertGreaterEqual(contrast(foreground, background), 4.5,
                                    f'{foreground} on {background}')

    def test_accessible_live_regions_and_labels(self):
        self.assertIn('aria-live="polite"', PAGE)
        self.assertIn('role="log"', PAGE)
        self.assertIn('aria-label=', PAGE)
        self.assertIn('role="alert"', PAGE)
        self.assertIn('Escape', PAGE)  # keyboard dismissal of dialogs

    def test_no_emoji_as_icons(self):
        emoji = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF]')
        self.assertIsNone(emoji.search(PAGE))

    def test_d67_no_important_or_generic_surface_override(self):
        self.assertNotIn('!important', CSS.replace('no !important',''))
        self.assertIn('section:not(.command-band):not(.expert-hero):not(.hero)', CSS)
        self.assertIn('.expert-hero .cardactions button', CSS)
        self.assertIn('.command-metrics button{', CSS)
        self.assertIn('minmax(96px,1fr)', CSS)  # metrics never squeeze to vertical text

    def test_d67_modal_has_no_page_chrome_and_rtl_safe_width(self):
        self.assertEqual(PAGE.count('command-band'), 1)  # page only, never modal
        self.assertIn('.shade>article[role=dialog]{width:min(760px,100%)', CSS)
        self.assertIn('word-break:normal', CSS)

    def test_d68_no_admin_hub_elements_registered_sources_only(self):
        # Owner 2026-12-20: Admin Hub elements banned; registered sources only.
        self.assertNotIn('Admin Hub', CSS)
        self.assertNotIn('--tblr', CSS)
        self.assertIn('D68 bold redesign, ALL pages, registered sources only', CSS)
        for marker in ('AffectUI', 'Claude-Office', 'agents-office'):
            self.assertIn(marker, CSS)
        import json
        sources = json.loads((ROOT / 'registry/design-sources.json').read_text())
        hub = [x for x in sources if 'Admin Hub' in x['name']]
        self.assertEqual(len(hub), 1)
        self.assertEqual(hub[0]['status'], 'hold')  # excluded from candidates
        self.assertIn('HELD by owner', hub[0]['guidance'])

    def test_d67_all_experts_measurable_gate(self):
        import json
        roles = list((ROOT / 'roles').glob('*.md'))
        self.assertEqual(len(roles), 21)
        for role in roles:
            self.assertIn('D67 measurable precision gate', role.read_text(), role.name)
        policy = json.loads((ROOT / 'registry/expert-operating-policy.json').read_text())
        self.assertIn('D67', policy['english']); self.assertIn('D67', policy['arabic'])
        evidence = (ROOT / 'scripts/nx_engineering_evidence.py').read_text()
        self.assertIn('measurable-precision', evidence)

    def test_d69_decision_inbox_and_affectui(self):
        # Pending queue shows only proposed; decided cards leave it for history.
        self.assertIn("learning.filter(x=>x.status==='proposed')", PAGE)
        self.assertIn('learning-history', PAGE)
        self.assertIn('decision-card', PAGE)
        self.assertIn('اعتماد لإعداد PR', PAGE)
        self.assertIn('استبعاد', PAGE)
        self.assertIn('reviewAllLearning', PAGE)
        # Optimistic removal: status flips locally before the server round-trip.
        self.assertIn("Learn(learning.map(x=>x.id===id?{...x,status}:x))", PAGE)
        # AffectUI surfaces present, no Admin Hub revival, no !important rules.
        for marker in ('.decision-card','.toolcall-card','.session-pill','decisionIn'):
            self.assertIn(marker, CSS)
        self.assertNotIn('--tblr', CSS)
        import re as _re
        rules = _re.findall(r'[^/*]\s*!important', _re.sub(r'/\*.*?\*/', '', CSS, flags=_re.S))
        self.assertEqual(rules, [])
        # Decision action contrast pairs meet WCAG AA.
        for fg,bg in (('#ffffff','#144272'),('#ffffff','#0B2545'),
                      ('#B42318','#ffffff'),('#8A2418','#FDECEA')):
            self.assertGreaterEqual(contrast(fg,bg), 4.5, f'{fg} on {bg}')

    def test_d69_all_experts_professionalism_gate(self):
        import hashlib, json
        roles = sorted((ROOT / 'roles').glob('*.md'))
        self.assertEqual(len(roles), 21)
        guides = json.loads((ROOT / 'registry/expert-guides-ar.json').read_text())['guides']
        for role in roles:
            text = role.read_text()
            self.assertIn('D69 professionalism gate', text, role.name)
            self.assertIn('affectui', text.lower(), role.name)
            entry = guides[role.stem]
            self.assertIn('بوابة احترافية D69', entry['arabic'], role.name)
            self.assertEqual(entry['source_sha256'],
                             hashlib.sha256(text.encode()).hexdigest(), role.name)
        policy = json.loads((ROOT / 'registry/expert-operating-policy.json').read_text())
        self.assertIn('D69 professionalism', policy['english'])
        self.assertIn('D69', policy['arabic'])

    def test_d70_actual_affectui_components_no_imitation(self):
        # Actual vendored components imported and rendered, not CSS imitation.
        for comp in ('Button','Card','Badge','Avatar','DecisionInbox',
                     'ToolCallCard','TextField','EmptyState','ProgressTracker',
                     'SegmentedControl','NumberTicker'):
            self.assertIn(comp, PAGE, comp)
            self.assertIn("vendor/affectui/", PAGE)
        vendor = ROOT / 'console/app/vendor/affectui'
        for f in ('button-clean.tsx','decision-inbox-clean.tsx',
                  'tool-call-card-clean.tsx','LICENSE','PROVENANCE.md'):
            self.assertTrue((vendor / f).exists(), f)
        self.assertIn('MIT', (vendor / 'LICENSE').read_text())
        self.assertIn('e38ca818', (vendor / 'PROVENANCE.md').read_text())
        # No held-source revival, no !important.
        self.assertNotIn('--tblr', CSS)
        import re as _re
        self.assertEqual(_re.findall(r'[^/*]\s*!important',
                         _re.sub(r'/\*.*?\*/', '', CSS, flags=_re.S)), [])
        # D70 gate in every expert role + policy.
        roles = sorted((ROOT / 'roles').glob('*.md'))
        self.assertEqual(len(roles), 21)
        for role in roles:
            self.assertIn('D70 no-imitation gate', role.read_text(), role.name)
        import json as _json
        policy = _json.loads((ROOT / 'registry/expert-operating-policy.json').read_text())
        self.assertIn('D70', policy['english']); self.assertIn('D70', policy['arabic'])
        # D72 strict commitments + no navy dominance.
        for role in roles:
            self.assertIn('D72 strict commitments gate', role.read_text(), role.name)
            self.assertIn('no navy dominance', role.read_text(), role.name)
        self.assertIn('D72 strict commitments', policy['english'])
        self.assertIn('NO navy dominance', policy['english'])
        self.assertIn('D72', policy['arabic'])
        for banned in ('main.page>header{background:linear-gradient(120deg,#0B2545',
                       '.command-band{background:linear-gradient(120deg,#0E2B50',
                       'aside{background:linear-gradient(180deg,#081A33'):
            self.assertNotIn(banned, CSS)
        self.assertIn('main.page>header{background:#FFFFFF', CSS)
        self.assertIn('.command-band{background:#FFFFFF', CSS)
        self.assertIn('aside{background:#FFFFFF', CSS)

    def test_d73_office_pilot_source_evidence_and_enforcement(self):
        # Pilot is مراقبة الوكلاء only; source application must be in code.
        self.assertIn('data-pilot="office-d73"', PAGE)
        self.assertIn('affectui:e38ca818', PAGE)
        office = PAGE[PAGE.index('function officeSurface'):PAGE.index('function roadmap') if 'function roadmap' in PAGE[PAGE.index('function officeSurface'):] else len(PAGE)]
        for comp in ('<Card','<Badge','<Button','<NumberTicker','<ProgressTracker','<EmptyState'):
            self.assertIn(comp, office, comp)
        for marker in ('.pilot-office .office-head{background:#FFFFFF',
                       'min-height:44px','prefers-reduced-motion'):
            self.assertIn(marker, CSS)
        # No navy-dominant pilot surface.
        pilot = CSS[CSS.index('/* D73 pilot'):]
        for banned in ('#0b2545','#0B2545','#081A33','linear-gradient(115deg,#0b2545'):
            self.assertNotIn(banned, pilot)
        # Measurable AA contrast for pilot text pairs on white.
        def lum(hexv):
            rgb=[int(hexv[i:i+2],16)/255 for i in (1,3,5)]
            rgb=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in rgb]
            return 0.2126*rgb[0]+0.7152*rgb[1]+0.0722*rgb[2]
        for fg in ('#14213D','#475569','#205295'):
            ratio=(lum('#FFFFFF')+0.05)/(lum(fg)+0.05)
            self.assertGreaterEqual(ratio,4.5,(fg,ratio))

    def test_d74_agent_sources_registered_and_applied(self):
        import json
        sources={x['name']:x for x in json.load(open('registry/design-sources.json'))}
        self.assertEqual(sources['agents-ui/agents-kit']['status'],'hold')
        self.assertIn('Non-Commercial',sources['agents-ui/agents-kit']['licenseHint'])
        self.assertIn('Apache-2.0',sources['codesweep-ai/ui']['licenseHint'])
        self.assertEqual(sources['vivek100/AgenticGenUI']['licenseHint'],'MIT')
        office=PAGE[PAGE.index('function officeSurface'):]
        for marker in ('codesweep-ai/ui:Apache-2.0:AgentStatus,PulseBadge','vivek100/AgenticGenUI:MIT:Timeline,ChecklistWithProgress','agent-status-strip','pipeline-timeline','pulse-badge'):
            self.assertIn(marker,office,marker)
        self.assertNotIn('agents-kit',office)
        for marker in ('.pilot-office .agent-status-strip','.pilot-office .pipeline-timeline','min-height:44px'):
            self.assertIn(marker,CSS)

    def test_d75_visual_audit_root_fixes(self):
        # CSP blocks injected vendor <style>; build must extract vendor CSS.
        build=open('console/vps/build.sh').read()
        self.assertIn("const css = /\* css \*/",build)
        self.assertIn("public/app.css",build)
        ticker=open('console/app/vendor/affectui/number-ticker.tsx').read()
        self.assertIn('locale ?? "en-US"',ticker)
        for marker in ('.live-ticker small{color:#144272','white-space:nowrap;min-height:44px','.ui-estc__icon>svg{width:18px'):
            self.assertIn(marker,CSS,marker)
        self.assertIn("tab===8?'النظام'",PAGE)

    def test_d76_shadcn_redevelopment_evidence(self):
        ui=open('console/app/vendor/shadcn/ui.tsx').read()
        prov=open('console/app/vendor/shadcn/PROVENANCE.md').read()
        for marker in ('buttonVariants','data-slot="button"','data-slot="card"','data-slot="table"','data-slot="input"','data-slot="badge"','Skeleton','Alert'):
            self.assertIn(marker,ui,marker)
        self.assertIn('shadcn-ui/ui',prov); self.assertIn('MIT',prov)
        for marker in ('vendor/shadcn/ui','data-applied-source="shadcn-ui/ui"','UiButton variant="outline"','ui-table'):
            self.assertIn(marker,PAGE,marker)
        for marker in ('--primary:#205295','--radius:.625rem','.ui-button-default{background:var(--primary);color:var(--primary-foreground)}','.ui-table tbody tr:hover','min-height:44px'):
            self.assertIn(marker,CSS,marker)
        self.assertNotIn('!important',CSS[CSS.index('D76 shadcn'):])
        build=open('console/vps/build.sh').read()
        self.assertIn('vendor/shadcn',build)

if __name__ == '__main__':
    unittest.main()
