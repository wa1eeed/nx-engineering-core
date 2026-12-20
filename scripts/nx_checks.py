"""Read-only required workflow inventory. Never download logs, artifacts or PR code."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import URLError
from urllib.request import build_opener, HTTPRedirectHandler, Request


def check(condition):
    if not condition:
        raise ValueError("Invalid, incomplete or inconsistent workflow evidence")


def validate(policy, sha):
    check(re.fullmatch("[0-9a-f]{40}", sha))
    check(re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_-][A-Za-z0-9_.-]*", policy["repository"]))
    check(policy["event"] in ("push", "pull_request", "workflow_dispatch", "schedule"))
    for key in ("project", "component", "branch"):
        check(isinstance(policy[key], str) and policy[key].strip())
    seen = set()
    check(0 < len(policy["workflows"]) <= 20)
    for w in policy["workflows"]:
        check(type(w["id"]) is int and w["id"] > 0 and w["id"] not in seen)
        seen.add(w["id"])
        check(re.fullmatch(r"\.github/workflows/[\w.-]+\.ya?ml", w["path"]))
        check(isinstance(w["jobs"], dict) and 0 < len(w["jobs"]) <= 100)
        for name, owner in w["jobs"].items():
            check(0 < len(name.strip()) <= 100 and re.fullmatch("[a-z0-9-]+", owner))


def evaluate(policy, sha, bundles):
    validate(policy, sha)
    latest = {}
    expected = {w["id"]: w for w in policy["workflows"]}
    for bundle in bundles:
        run = bundle["run"]
        wid = run["workflow_id"]
        check(wid in expected and run["path"] == expected[wid]["path"])
        check(run["repository"]["full_name"] == policy["repository"] ==
              run["head_repository"]["full_name"])
        check(run["head_sha"] == sha and run["head_branch"] == policy["branch"]
              and run["event"] == policy["event"])
        for k in ("run_number", "run_attempt", "id"):
            check(type(run[k]) is int and run[k] > 0)
        rank = (run["run_number"], run["run_attempt"])
        if wid in latest:
            check(rank != latest[wid][0])
            if rank < latest[wid][0]:
                continue
        latest[wid] = rank, bundle
    rows = []
    for wid, spec in expected.items():
        run, jobs = {}, {}
        if wid in latest:
            bundle = latest[wid][1]
            run = bundle["run"]
            page = bundle["jobs"]
            check(page["total_count"] == len(page["jobs"]) <= 100)
            seen = set()
            for j in page["jobs"]:
                check(j["head_sha"] == sha and j["run_id"] == run["id"] and
                      j["run_attempt"] == run["run_attempt"])
                check(type(j["id"]) is int and j["id"] > 0 and j["id"] not in seen)
                seen.add(j["id"])
                check(j["name"] not in jobs)
                jobs[j["name"]] = j
        for name, owner in spec["jobs"].items():
            j = jobs.get(name)
            state = "unknown"
            if j and j["status"] == "completed" and run["status"] == "completed":
                if j["conclusion"] == "success" and run["conclusion"] == "success":
                    state = "passed"
                elif j["conclusion"] == "failure" or run["conclusion"] == "failure":
                    state = "failed"
            rows.append(dict(control=f"check/{wid}/{name}", owner=owner, signal=state,
                             run=run.get("id"), number=run.get("run_number",0),
                             attempt=run.get("run_attempt",0), job=j["id"] if j else None))
    return rows


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get(path):
    headers = {"Accept":"application/vnd.github+json", "User-Agent":"nx-evidence"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    req = Request("https://api.github.com/repos/" + path, headers=headers)
    with build_opener(NoRedirect()).open(req, timeout=15) as response:
        return json.loads(response.read(8_000_000))


def collect(policy, sha, fetch=get):
    validate(policy, sha)
    base = policy["repository"] + "/actions/"
    bundles = []
    for w in policy["workflows"]:
        url = base + f"workflows/{w['id']}/runs?head_sha={sha}&event={policy['event']}&per_page=100"
        page = fetch(url)
        check(page["total_count"] == len(page["workflow_runs"]) <= 100)
        runs = [r for r in page["workflow_runs"] if r["head_branch"] == policy["branch"]]
        if not runs:
            continue
        run = max(runs, key=lambda r: (r["run_number"], r["run_attempt"]))
        check(type(run["id"]) is int and type(run["run_attempt"]) is int)
        jobs = fetch(base + f"runs/{run['id']}/attempts/{run['run_attempt']}/jobs?per_page=100")
        bundles.append(dict(run=run, jobs=jobs))
    return evaluate(policy, sha, bundles)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("policy", type=Path)
    parser.add_argument("revision")
    args = parser.parse_args()
    try:
        rows = collect(json.loads(args.policy.read_text()), args.revision)
        passed = sum(r["signal"] == "passed" for r in rows)
        print(json.dumps(dict(checks=rows, revision=args.revision, deployment_authorized=False)))
        if os.getenv("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as s:
                s.write(f"## Required checks\n\n{passed}/{len(rows)} passed at {args.revision}. No deployment authority.\n")
        sys.exit(0 if passed == len(rows) else 2)
    except (KeyError, TypeError, ValueError, URLError, OSError):
        sys.exit("Unable to verify required workflow inventory")
