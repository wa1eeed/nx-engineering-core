"""Read-only evidence triage over committed blobs, independent of AI providers."""
import argparse
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

LIMIT = 256 * 1024
MAX_FILES = 240
MAX_BYTES = 8 * 1024 * 1024
DOC = r"(?:[^/]+\.md|docs/.+\.md)"
CI = r"\.github/workflows/[^/]+\.ya?ml"
# Every expression in a rule must match within the same file.
RULES = {
    "environment-separation": ("devops-engineer", "release", DOC,
        [r"\bstaging\b", r"\bproduction\b"],
        "Verify distinct identities, storage and secrets with dated deployment evidence."),
    "application-rollback": ("devops-engineer", "release", DOC,
        [r"(?m)^#{1,6}[ \t]+[^\n]*(?:\brollback\b|التراجع عن (?:النشر|الإصدار))", r"deploy|release|نشر|إطلاق"],
        "Rehearse reverting the application against the migrated schema."),
    "data-restore": ("database-engineer", "release", DOC,
        [r"backup|نسخ احتياطي|نسخة احتياط", r"restore|استعاد|استرجاع|PITR"],
        "Request dated isolated restore results, integrity checks and measured RTO/RPO."),
    "maintenance-writes": ("backend-engineer", "release", DOC,
        [r"maintenance|صيانة", r"read.only|write freeze|منع الكتابة|إيقاف الكتابة|للقراءة فقط"],
        "Verify server write controls, job draining, callback handling and replay."),
    "api-reference": ("documentation-engineer", "review", DOC,
        [r"(?im)^#.*(?:API|واجهات البرمجة)", r"(?i)\b(?:GET|POST|PUT|PATCH|DELETE)\b"],
        "Compare documented operations with current routes and error responses."),
    "api-schema": ("documentation-engineer", "review",
        r"(?:.*/)?(?:[^/]*(?:openapi|swagger)[^/]*\.(?:json|ya?ml)|main\.ts)",
        [r"""(?mi)^\s*["']?(?:openapi|swagger)["']?\s*:|SwaggerModule\.createDocument\("""],
        "Check generated schemas and external contracts before proposing new files."),
    "ci-test-intent": ("qa-engineer", "review", CI,
        [r"(?im)^[ \t]*(?:-[ \t]*)?(?:run:[ \t]*)?(?:npm|pnpm|yarn|python3|node)\s+.*(?:\btest\b(?!:setup)|\be2e\b|\bpytest\b)"],
        "Inspect the actual run, skipped jobs and required checks at this revision."),
    "product-typography": ("design-system-engineer", "review", r"(?:.*/)?design\.md",
        [r"font-family|typography|Tajawal|IBM Plex Sans Arabic|الخطوط"],
        "Preserve product typography. Review local tokens before any migration."),
    "component-stories": ("design-reviewer", "review", r"(?:.*/)?[^/]+\.stories\.[jt]sx?",
        [r"export\s+(?:default|const)"],
        "Check equivalent fixtures, RTL, denied, loading and recovery states."),
}


def eligible(path):
    return not any(part.startswith('.') and part != '.github' for part in path.split('/')) and any(
        re.fullmatch(rule[2], path, re.I) for rule in RULES.values())


def assess(files, revision, scope="selected", skipped=0):
    controls = []
    for name, (owner, gate, pattern, signals, action) in RULES.items():
        evidence = []
        for path, body in sorted(files.items()):
            if not re.fullmatch(pattern, path, re.I):
                continue
            hits = [re.search(s, body, re.I) for s in signals]
            if all(hits):
                lines = sorted({1 + body.count("\n", 0, hit.start()) for hit in hits})
                evidence.append(dict(path=path, lines=lines))
        controls.append(dict(control=name, owner=owner, gate=gate, next_action=action,
                             state="candidate" if evidence else "unknown", evidence=evidence))
    return dict(schema=1, revision=revision, scope=scope, skipped=skipped,
                files_read=len(files), evidence="content-signals", controls=controls)


def scan(root):
    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args])
    rev = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    files, skipped, total = {}, 0, 0
    for entry in git("ls-tree", "-rlz", rev).split(b"\0"):
        if not entry:
            continue
        header, raw = entry.split(b"\t", 1)
        mode, kind, sha, size = header.split()
        path = raw.decode("utf-8", "replace")
        if not eligible(path):
            continue
        if (mode not in (b"100644", b"100755") or kind != b"blob" or
                int(size) > LIMIT or total + int(size) > MAX_BYTES or len(files) >= MAX_FILES):
            skipped += 1
            continue
        data = git("cat-file", "blob", sha.decode())
        total += len(data)
        try:
            files[path] = data.decode("utf-8")
        except UnicodeDecodeError:
            skipped += 1
    return assess(files, rev, "eligible-committed-blobs", skipped)


def events(report, project, timestamp):
    # Attribute checks to the scanner, never to the proposed human/AI reviewer.
    return [dict(id=f"{report['revision']}/{timestamp}/{c['control']}",
                 task=c["control"], project=project, at=timestamp, expert="NX Scanner",
                 state="unknown", summary=f"{c['state']} → {c['owner']} · {c['next_action']}",
                 proof=report["revision"]) for c in report["controls"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repository", type=Path)
    parser.add_argument("--events", metavar="PROJECT", help="Export scanner observations to the office viewer")
    args = parser.parse_args()
    report = scan(args.repository)
    if args.events is not None:
        if not args.events.strip() or len(args.events) > 100:
            parser.error("Supply a short project label")
        report = events(report, args.events, datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"))
    print(json.dumps(report, indent=2))
