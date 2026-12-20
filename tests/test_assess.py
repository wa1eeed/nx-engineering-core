import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.nx_assess import assess, events, scan


def rows(files):
    return {c["control"]: c for c in assess(files, "abc")["controls"]}


class AssessmentTests(unittest.TestCase):
    def test_no_business_rollback(self):
        r = rows({"docs/api.md": "# API\nPOST /revert التراجع عن عملية\nrelease"})
        self.assertEqual(r["application-rollback"]["state"], "unknown")
        self.assertEqual(r["api-reference"]["evidence"][0]["lines"], [1, 2])
        self.assertEqual(r["api-schema"]["state"], "unknown")

    def test_setup_is_not_execution(self):
        p = ".github/workflows/ci.yml"
        setup = "  run: pnpm --filter db test:setup"
        self.assertEqual(rows({p: setup})["ci-test-intent"]["state"], "unknown")
        r = rows({p: setup+"\n  run: pnpm --filter api test:e2e"})
        self.assertEqual(r["ci-test-intent"]["evidence"][0]["lines"], [2])

    def test_do_not_join_unrelated_files(self):
        self.assertEqual(rows({"docs/a.md": "staging", "docs/b.md": "production"})
                         ["environment-separation"]["state"], "unknown")

    def test_committed_only(self):
        with tempfile.TemporaryDirectory() as d:
            def git(*args):
                subprocess.run(["git", "-C", d, *args], check=True, capture_output=True)
            git("init")
            root = Path(d)
            (root/"README.md").write_text("# Rollback\ndeploy\nPRIVATE_LITERAL")
            (root/"DESIGN.md").symlink_to("README.md")
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=t@example.invalid", "commit", "-m", "test")
            (root/"README.md").write_text("staging production")
            r = scan(d)
            self.assertEqual(r["skipped"], 1)
            self.assertEqual(r["files_read"], 1)
            self.assertNotIn("PRIVATE_LITERAL", str(r))
            self.assertEqual(r["controls"][0]["state"], "unknown")
            self.assertEqual(r["controls"][1]["state"], "candidate")
            self.assertEqual((root/"README.md").read_text(), "staging production")
            self.assertTrue(all(e["expert"] == "NX Scanner" and e["state"] == "unknown"
                                for e in events(r, "demo", "2026-01-01T00:00:00Z")))

class JobTests(unittest.TestCase):
    def test_job_redaction_and_revision(self):
        from scripts.nx_jobs import observations
        rev = 'a'*40
        job = dict(id=12, run_id=2, head_sha=rev, name='gitleaks PRIVATE',
                   completed_at='2026-01-01T00:00:00Z', conclusion='failure')
        payload = dict(total_count=1, jobs=[job])
        r = observations(payload, rev, 'demo')[0]
        self.assertEqual(r['state'], 'failed')
        self.assertNotIn('PRIVATE', str(r))
        self.assertIn('cybersecurity-engineer', r['summary'])
        for conclusion, expected in [('success','passed'),('skipped','unknown'),('cancelled','unknown')]:
            job['conclusion'] = conclusion
            self.assertEqual(observations(payload, rev, 'demo')[0]['state'], expected)
        with self.assertRaises(ValueError):
            observations(payload, 'b'*40, 'demo')
        payload['total_count'] = 2
        with self.assertRaises(ValueError):
            observations(payload, rev, 'demo')
