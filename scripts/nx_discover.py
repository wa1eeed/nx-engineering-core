"""Inspect tracked paths only. No network, writes or product code execution."""
import argparse
import json
import re
import subprocess

RULES = {
    "local-rules": (r"(^|/)(agents|guidelines|claude)\.md$", "technical-lead"),
    "design": (r"(^|/)(design\.md|tokens\.(css|json|ts))$", "design-system-engineer"),
    "component-examples": (r"(^|/)(\.storybook/|[^/]+\.stories\.)", "design-reviewer"),
    "environment-guide": (r"(environment|staging).*\.md$", "devops-engineer"),
    "recovery-guide": (r"(runbook|rollback|recovery).*\.md$", "devops-engineer"),
    "automation": (r"^\.github/workflows/.*\.ya?ml$", "technical-lead"),
    "schema": (r"(schema\.prisma|migrations/.*\.sql)$", "database-engineer"),
    "api-contract": (r"(openapi|swagger).*\.(yaml|yml|json)$", "documentation-engineer"),
    "core-team": (r"^\.nx/team\.json$", "technical-lead"),
}


def inspect(paths, revision):
    rows = []
    for key, (pattern, owner) in RULES.items():
        matches = sorted(p for p in paths if re.search(pattern, p, re.I))
        rows.append(dict(control=key, owner=owner, paths=matches,
                         state="candidate" if matches else "unknown",
                         next_action="verify contents and currency" if matches else
                         "check equivalent controls before proposing work"))
    return dict(revision=revision, evidence="paths-only", controls=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repository")
    args = parser.parse_args()
    def git(*args_):
        return subprocess.check_output(["git", "-C", args.repository, *args_])
    rev = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    paths = git("ls-tree", "-rz", "--name-only", rev).decode(errors="replace").split("\0")
    print(json.dumps(inspect(paths, rev), indent=2))
