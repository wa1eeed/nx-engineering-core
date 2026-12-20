import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ContinuityTests(unittest.TestCase):
    def test_entry_points(self):
        for name in ("AGENTS.md", "CLAUDE.md", "README.md", "docs/OWNER_GUIDE_AR.md"):
            self.assertIn("docs/START_HERE.md", (ROOT / name).read_text())
        self.assertIn("@AGENTS.md", (ROOT / "CLAUDE.md").read_text())

    def test_handoff_links(self):
        path = ROOT / "docs/START_HERE.md"
        links = re.findall(r"\]\(([^)]+)\)", path.read_text())
        self.assertTrue(links)
        for link in links:
            if not link.startswith("https://"):
                self.assertTrue((path.parent / link).exists(), link)
