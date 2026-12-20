import json
import unittest
from scripts.nx_design import ROOT, shortlist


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
