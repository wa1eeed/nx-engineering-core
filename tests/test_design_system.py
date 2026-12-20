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
        pairs = [('#102c37', '#f3f6f7'), ('#d2e4e8', '#102832'),
                 ('#ffffff', '#087963'), ('#ad3925', '#ffebe9'),
                 ('#007253', '#dcf8ed'), ('#91570b', '#fff2db')]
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


if __name__ == '__main__':
    unittest.main()
