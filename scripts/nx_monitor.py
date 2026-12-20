"""Compare public upstream heads without downloading or executing upstream code."""
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def head(repo):
    with urlopen(f'https://api.github.com/repos/{repo}/commits?per_page=1', timeout=12) as response:
        return json.load(response)[0]['sha']


def report(fetch=head):
    roles = json.loads((ROOT/'registry/experts.json').read_text())['experts']
    refs = json.loads((ROOT/'registry/resources.json').read_text())
    for key, ref in refs.items():
        repo = ref['repository']
        base = ref['baseline']
        if not re.fullmatch(r'[\w.-]+/[\w.-]+',repo) or not re.fullmatch('[a-f0-9]{40}',base):
            raise ValueError('Invalid reference')
        row = dict(source=repo, baseline=base, adoption=ref['status'],
                   experts=[r['id'] for r in roles if key in r['resources']])
        try:
            sha = fetch(repo)
            if not re.fullmatch('[a-f0-9]{40}',sha):
                raise ValueError('Invalid head')
            row.update(head=sha, state='unchanged' if base==sha else 'review')
            if base!=sha:
                row['diff']=f'https://github.com/{repo}/compare/{base}...{sha}'
        except (OSError, ValueError, LookupError, TypeError) as exc:
            row.update(state='unknown', error=type(exc).__name__)
        yield row


if __name__ == '__main__':
    rows = list(report())
    print(json.dumps(rows,indent=2))
    sys.exit(1 if any(x['state']=='unknown' for x in rows) else 0)
