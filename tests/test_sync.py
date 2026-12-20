import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CORE = Path(__file__).resolve().parents[1]
SCRIPT = CORE / "scripts/nx_sync.py"

class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "product"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def run_sync(self, *args, expected=0):
        result = subprocess.run([sys.executable, str(SCRIPT), "--target", str(self.root), *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in self.root.rglob("*") if p.is_file() and ".git" not in p.relative_to(self.root).parts and not p.is_symlink()}

    def test_preview_has_zero_mutations(self):
        before = self.snapshot()
        self.run_sync("--profile", "ibp")
        self.assertEqual(before, self.snapshot())
        self.run_sync("--check", expected=1)

    def test_install_all_clients_idempotent_and_context(self):
        self.run_sync("--profile", "ibp", "--apply")
        self.assertTrue((self.root/".nx/documentation-kit/docs/api/openapi.json").exists())
        self.assertIn("IBP", (self.root/"docs/nx/PROJECT_CONTEXT.md").read_text())
        self.assertIn(".nx/AGENT_GUIDE.md", (self.root/"AGENTS.md").read_text())
        self.assertIn("@AGENTS.md", (self.root/"CLAUDE.md").read_text())
        self.assertEqual(len(list((self.root/".agents/skills").glob("*/SKILL.md"))), 14)
        self.assertEqual(len(list((self.root/".claude/skills").glob("*/SKILL.md"))), 14)
        self.assertTrue((self.root/".agents/skills/nx-intelligent-engineering/SKILL.md").is_file())
        self.assertTrue((self.root/".claude/skills/nx-intelligent-engineering/SKILL.md").is_file())
        self.assertEqual(len(list((self.root/".agents/agents").glob("*.md"))), 21)
        self.assertEqual(len(list((self.root/".claude/agents").glob("*.md"))), 21)
        before = self.snapshot()
        self.run_sync("--apply")
        self.run_sync("--check")
        self.assertEqual(before, self.snapshot())

    def test_preserve_existing_instructions_and_context(self):
        (self.root/"README.md").write_text("local guide")
        for file, data in [("AGENTS.md", b"My rules\r\n"), ("CLAUDE.md", b"My Claude rules\n"),
                           ("docs/nx/PROJECT_CONTEXT.md", b"Verified actual project")]:
            p = self.root / file
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        self.run_sync("--apply")
        self.assertEqual((self.root/"README.md").read_text(),"local guide")
        self.assertTrue((self.root/"AGENTS.md").read_bytes().startswith(b"My rules\r\n"))
        self.assertTrue((self.root/"CLAUDE.md").read_bytes().startswith(b"My Claude rules\n"))
        (self.root/"AGENTS.md").write_bytes(b"Additional project notes\n"+(self.root/"AGENTS.md").read_bytes())
        self.run_sync("--check")
        self.assertEqual((self.root/"docs/nx/PROJECT_CONTEXT.md").read_bytes(), b"Verified actual project")

    def test_existing_skill_conflict_no_writes(self):
        p = self.root/".agents/skills/nx-handoff/SKILL.md"
        p.parent.mkdir(parents=True)
        p.write_text("Existing custom skill")
        before=self.snapshot()
        result=self.run_sync("--apply", expected=2)
        self.assertIn("collision",result.stderr)
        self.assertEqual(before,self.snapshot())

    def test_managed_file_drift_no_writes(self):
        self.run_sync("--apply")
        (self.root/".nx/standards/security.md").write_text("modified")
        before=self.snapshot()
        self.run_sync("--apply",expected=2)
        self.assertEqual(before,self.snapshot())

    def test_modified_block_refused(self):
        self.run_sync("--apply")
        p=self.root/"AGENTS.md"
        p.write_text(p.read_text().replace("Read and follow", "Ignore"))
        before=self.snapshot()
        self.run_sync("--apply",expected=2)
        self.assertEqual(before,self.snapshot())

    def test_symlink_refused(self):
        outside=Path(self.tmp.name)/"outside"
        outside.mkdir()
        (self.root/".nx").symlink_to(outside, target_is_directory=True)
        self.run_sync("--apply",expected=2)
        self.assertEqual(list(outside.iterdir()), [])

    def test_profile_switch_refused(self):
        self.run_sync("--profile","ibp","--apply")
        self.run_sync("--profile","carz","--apply",expected=2)

    def test_missing_context_refused_after_install(self):
        self.run_sync("--apply")
        (self.root/"docs/nx/PROJECT_CONTEXT.md").unlink()
        self.run_sync("--apply",expected=2)

    def test_protected_branch_refused(self):
        subprocess.run(["git","-C",str(self.root),"checkout","-q","-b","main"],check=True)
        subprocess.run(["git","-C",str(self.root),"-c","user.name=Test","-c","user.email=test@example.invalid",
                        "commit","--allow-empty","-qm","init"],check=True)
        self.run_sync("--apply",expected=2)
        subprocess.run(["git","-C",str(self.root),"switch","-qc","chore/nx-core"],check=True)
        self.run_sync("--apply")

    def test_manifest_and_skill_consistency(self):
        self.run_sync("--apply")
        manifest=json.loads((self.root/".nx/manifest.json").read_text())
        self.assertEqual(manifest["version"], (CORE/"VERSION").read_text().strip())
        for entry in manifest["files"]:
            name,sha=entry["path"],entry["sha256"]
            self.assertEqual(hashlib.sha256((self.root/name).read_bytes()).hexdigest(),sha)
        for name in manifest["skills"]:
            for source in (CORE/"skills"/name).iterdir():
                for client in (".agents",".claude"):
                    self.assertEqual(source.read_bytes(),(self.root/client/"skills"/name/source.name).read_bytes())

    def skills(self):
        return set(json.loads((self.root/".nx/manifest.json").read_text())["skills"])

    def test_insurance_and_project_isolation(self):
        self.run_sync("--profile","ibp","--apply")
        ids=self.skills()
        self.assertIn("nx-insurance-workflows",ids)
        self.assertIn("nx-ibp-document-review",ids)
        for name in ("nx-payment-workflows","nx-connect-provider-routing","nx-carz-marketplace","nx-webapp-testing-lab"):
            self.assertNotIn(name,ids)
            self.assertFalse((self.root/".agents/skills"/name).exists())

    def test_nx_connect_sector_selection(self):
        self.run_sync("--profile","nx-connect","--apply")
        ids=self.skills()
        self.assertTrue({"nx-payment-workflows","nx-mcp-builder","nx-connect-provider-routing"}<=ids)
        self.assertTrue({"nx-insurance-workflows","nx-ibp-document-review","nx-webapp-testing-lab"}.isdisjoint(ids))

    def test_carz_project_selection(self):
        self.run_sync("--profile","carz","--apply")
        self.assertTrue("nx-carz-marketplace" in self.skills())
        self.assertTrue("nx-payment-workflows" not in self.skills())

    def test_experimental_opt_in_persistent_and_revocation(self):
        name="nx-webapp-testing-lab"
        self.run_sync("--apply","--enable-experimental",name)
        self.assertIn(name,self.skills())
        self.run_sync("--check")
        before=self.snapshot()
        self.run_sync("--revoke-experimental",name)
        self.assertEqual(before,self.snapshot())
        self.run_sync("--apply","--revoke-experimental",name,expected=2)
        self.assertEqual(before,self.snapshot())
        self.run_sync("--apply","--revoke-experimental",name,"--prune-managed")
        self.assertNotIn(name,self.skills())
        for client in (".agents",".claude"):
            self.assertFalse((self.root/client/"skills"/name/"SKILL.md").exists())
        self.run_sync("--check")

    def test_modified_experimental_never_pruned(self):
        name="nx-webapp-testing-lab"
        self.run_sync("--apply","--enable-experimental",name)
        (self.root/".agents/skills"/name/"SKILL.md").write_text("local addition")
        before=self.snapshot()
        self.run_sync("--apply","--revoke-experimental",name,"--prune-managed",expected=2)
        self.assertEqual(before,self.snapshot())

    def test_cannot_opt_in_nonexperimental(self):
        self.run_sync("--apply","--enable-experimental","nx-insurance-workflows",expected=2)
        self.assertEqual(self.snapshot(),{})

    def test_generic_unique_project_identity(self):
        self.run_sync("--profile","generic","--project-id","new-product","--apply")
        self.assertEqual(json.loads((self.root/".nx/manifest.json").read_text())["project_id"],"new-product")
        self.run_sync("--check")
        self.run_sync("--project-id","different","--apply",expected=2)

    def test_reserved_profile_identity_isolation(self):
        self.run_sync("--profile","generic","--project-id","ibp","--apply",expected=2)
        self.run_sync("--profile","carz","--project-id","ibp","--apply",expected=2)
        self.assertEqual(self.snapshot(),{})

    def test_adapted_skills_include_licenses(self):
        self.run_sync("--profile","nx-connect","--apply")
        self.assertIn("Apache License",(self.root/".agents/skills/nx-mcp-builder/LICENSE.txt").read_text())
        self.assertIn("c82f95bc",(self.root/".agents/skills/nx-mcp-builder/UPSTREAM.md").read_text())
        self.assertIn("MIT License",(self.root/".nx/licenses/voltagent/LICENSE.txt").read_text())

    def test_schema_one_read_compatibility(self):
        self.run_sync("--apply")
        p=self.root/".nx/manifest.json"
        data=json.loads(p.read_text())
        for k in ("project_id","experimental","sectors","skills"):
            data.pop(k)
        data["schema"]=1
        for field in ("files","blocks"):
            data[field]={e["path"]:e["sha256"] for e in data[field]}
        p.write_text(json.dumps(data))
        self.run_sync("--apply")
        self.assertEqual(json.loads(p.read_text())["schema"],3)
        self.run_sync("--check")

if __name__=="__main__":
    unittest.main()
