import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import sys

CORE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(CORE/"scripts"))
from nx_catalog import load_catalog,resolve,CatalogError

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)/"core"
        for d in ("registry","profiles","skills"):
            shutil.copytree(CORE/d,self.root/d)
    def tearDown(self): self.tmp.cleanup()
    def change(self, f):
        file=self.root/"registry/skills.json"
        doc=json.loads(file.read_text())
        f(doc["skills"])
        file.write_text(json.dumps(doc))
    def test_duplicate_id_rejected(self):
        self.change(lambda x:x.append(x[0].copy()))
        with self.assertRaises(CatalogError): load_catalog(self.root)
    def test_invalid_scope_rejected(self):
        self.change(lambda x:x[0].update(scope="global",projects=["ibp"]))
        with self.assertRaises(CatalogError): load_catalog(self.root)
    def test_unknown_fields_rejected(self):
        self.change(lambda x:x[0].update(unreviewed_command="do not run"))
        with self.assertRaises(CatalogError): load_catalog(self.root)
    def test_draft_retired_excluded(self):
        def update(records):
            for r in records:
                if r["id"]=="nx-handoff": r["status"]="draft"
                if r["id"]=="nx-insurance-workflows": r["status"]="retired"
        self.change(update)
        ids={x["id"] for x in resolve("ibp",core=self.root)["skills"]}
        self.assertTrue({"nx-handoff","nx-insurance-workflows"}.isdisjoint(ids))
    def test_unreviewed_executable_asset_refused(self):
        (self.root/"skills/nx-handoff/run.sh").write_text("unreviewed")
        with self.assertRaises(CatalogError): load_catalog(self.root)
    def test_role_of_sector_change(self):
        self.change(lambda x:next(r for r in x if r["id"]=="nx-handoff").update(scope="sector",sectors=["insurance"]))
        self.assertIn("nx-handoff",{x["id"] for x in resolve("ibp",core=self.root)["skills"]})
        self.assertNotIn("nx-handoff",{x["id"] for x in resolve("carz",core=self.root)["skills"]})

if __name__=="__main__": unittest.main()
