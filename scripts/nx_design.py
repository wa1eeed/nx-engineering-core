"""Read-only, offline design review queue. No external code is loaded."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "registry"


def shortlist(scope, role=None):
    rows = json.loads((ROOT / "design-sources.json").read_text())
    return [r for r in rows if r["scope"] == scope and
            (role is None or role in r["roles"])]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scope", choices=["web", "office", "media", "marketing", "mobile"])
    parser.add_argument("role", nargs="?")
    args = parser.parse_args()
    print(json.dumps(shortlist(args.scope, args.role), indent=2))
