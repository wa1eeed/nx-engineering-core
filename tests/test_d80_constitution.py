"""D80 anti-partial gate: every expert instruction rewritten, none left legacy."""
import json, pathlib, unittest
R = pathlib.Path(__file__).resolve().parents[1]
REQUIRED = ["D80 constitution", "Classify before", "Identity scope separation",
            "actually applied", "Anti-partial", "claim/progress/finish",
            "owner's visual judgment is acceptance", "Documentation in the same change",
            "two genuinely different", "Cybersecurity"]
FORBIDDEN_UNIVERSAL = ["Light AffectUI-style surfaces, NX blue accent only",
                       "NX blue accent only — no navy", "D72 strict commitments gate"]

class D80(unittest.TestCase):
    def test_every_role_rewritten(self):
        roles = sorted((R/"roles").glob("*.md"))
        self.assertEqual(len(roles), 21)
        for role in roles:
            text = role.read_text()
            for marker in REQUIRED:
                self.assertIn(marker, text, f"{role.name} missing {marker}")
            for bad in FORBIDDEN_UNIVERSAL:
                self.assertNotIn(bad, text, f"{role.name} legacy universal rule: {bad}")
            self.assertIn("Specialty deliverables", text, role.name)

    def test_every_standard_rewritten(self):
        for std in sorted((R/"standards").glob("*.md")):
            self.assertIn("D80 constitution", std.read_text(), std.name)

    def test_policy_and_auto_standards(self):
        policy = json.loads((R/"registry/expert-operating-policy.json").read_text())
        self.assertIn("D80", policy["english"]); self.assertIn("D80", policy["arabic"])
        self.assertIn("identity", policy["english"].lower())
        code = (R/"scripts/nx_engineering_evidence.py").read_text()
        self.assertIn("D80: classify first", code)
        self.assertNotIn("D72 strict commitments for every MCP connector", code)

    def test_constitution_doc_exists(self):
        text = (R/"docs/EXPERT_CONSTITUTION_D80.md").read_text()
        for marker in REQUIRED:
            self.assertIn(marker, text)

if __name__ == "__main__":
    unittest.main()
