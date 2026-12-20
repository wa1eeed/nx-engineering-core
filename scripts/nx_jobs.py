"""Convert a GitHub Actions jobs JSON export to bounded, redacted office events."""
import argparse
import json
from pathlib import Path
import re


def observations(payload, revision, project):
    if not re.fullmatch("[0-9a-f]{40}", revision) or not 0 < len(project.strip()) <= 100:
        raise ValueError("Invalid project or revision")
    jobs = payload["jobs"]
    if not jobs or len(jobs) != payload["total_count"] or len(jobs) > 2000:
        raise ValueError("Supply one complete run")
    result = []
    seen = set()
    for job in jobs:
        if job["head_sha"] != revision or job["run_id"] != jobs[0]["run_id"]:
            raise ValueError("Run or revision mismatch")
        key = job["id"]
        if type(key) is not int or key in seen or type(job["run_id"]) is not int:
            raise ValueError("Invalid job identity")
        seen.add(key)
        owner = ("cybersecurity-engineer" if re.search("security|gitleaks|secret|sast|sca\\b", job["name"], re.I)
                 else "qa-engineer")
        conclusion = job.get("conclusion")
        if conclusion in ("failure", "timed_out", "action_required", "startup_failure"):
            state, action = "failed", "Review failed job before relying on this check"
        elif conclusion == "success":
            state, action = "passed", "Job succeeded within its configured scope"
        else:
            state, action = "unknown", "Confirm completion and skipped steps"
        stamp = job.get("completed_at") or job.get("started_at") or job["created_at"]
        result.append(dict(project=project, task=f"Job {key}", expert="GitHub Actions",
                           at=stamp, id=f"actions/{key}/{stamp}/{state}", state=state,
                           summary=f"{action} · {owner}",
                           proof=f"{revision} / run {job['run_id']} / job {key}"))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("export", type=Path)
    parser.add_argument("revision")
    parser.add_argument("project")
    args = parser.parse_args()
    print(json.dumps(observations(json.loads(args.export.read_text()), args.revision, args.project)))
