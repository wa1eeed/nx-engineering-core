"""Reproduce one assigned evidence signal. No AI, approvals or product execution."""
import argparse
import json
from pathlib import Path

if __package__:
    from .nx_assess import RULES, scan
    from .nx_queue import packet, require
else:
    from nx_assess import RULES, scan
    from nx_queue import packet, require


def verify(db, key, seq, repository):
    work = packet(db, key, seq)
    name = work["control"]
    require(name in RULES, "Only content observations can be reproduced")
    report = scan(repository)
    require(report["revision"] == work["revision"], "Repository revision mismatch")
    result = next(c for c in report["controls"] if c["control"] == name)
    require(packet(db, key, seq) == work, "Assignment changed during verification")
    matched = result["evidence"] == work["references"] and result["state"] == work["signal"]
    return dict(worker="nx-content-verifier", project=key[0], component=key[1],
                control=name, revision=report["revision"], sequence=seq,
                reproduced=matched, signal=result["state"], skipped=report["skipped"],
                reference_count=len(result["evidence"]), review_required=True,
                approval_granted=False, deployment_authorized=False)


if __name__ == "__main__":
    import sqlite3
    parser = argparse.ArgumentParser()
    parser.add_argument("db", type=Path)
    parser.add_argument("project")
    parser.add_argument("component")
    parser.add_argument("control")
    parser.add_argument("sequence", type=int)
    parser.add_argument("repository", type=Path)
    args = parser.parse_args()
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
        output = verify(db, (args.project, args.component, args.control), args.sequence, args.repository)
        print(json.dumps(output))
        if not output["reproduced"] or output["skipped"]:
            raise SystemExit(2)
