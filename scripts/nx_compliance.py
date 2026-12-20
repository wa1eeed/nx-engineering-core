"""Compliance obligation expiry reminders (NX18, D32).

Obligations live in a private JSON file outside Core (service, authority,
opaque evidence reference, expiry date, owner role, reminder windows).
This tool validates them, reports overdue/due-soon items, and can record
idempotent reminder tasks in the shared office journal. It never claims
regulatory acceptance: expiry tracking is not approval.
"""
import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nx_office as office

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    require(ROOT not in Path(path).resolve().parents,
            'Store compliance obligations outside Core (private data)')
    data = json.loads(Path(path).read_text())
    require(isinstance(data, list) and len(data) <= 500, 'Obligations must be a bounded list')
    roles = office.ROLES
    seen = set()
    for item in data:
        require(isinstance(item, dict), 'Obligation must be an object')
        ident = item.get('id')
        require(isinstance(ident, str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{1,60}', ident),
                'Obligation id must be a slug')
        require(ident not in seen, f'Duplicate obligation {ident}')
        seen.add(ident)
        for field in ('service', 'authority', 'evidence_ref'):
            value = item.get(field)
            require(isinstance(value, str) and 0 < len(value.strip()) <= 120,
                    f'{field} required (max 120)')
        require(item.get('owner') in roles, 'Owner must be a registered expert role')
        date.fromisoformat(item.get('expires', ''))  # raises on malformed date
        windows = item.get('remind_days', [90, 30, 7])
        require(isinstance(windows, list) and windows
                and all(isinstance(w, int) and 0 <= w <= 365 for w in windows),
                'remind_days must be day counts 0-365')
        item['remind_days'] = sorted(set(windows), reverse=True)
    return data


def assess(obligations, today=None):
    today = today or date.today()
    rows = []
    for item in obligations:
        expires = date.fromisoformat(item['expires'])
        days = (expires - today).days
        if days < 0:
            state = 'overdue'
        elif days <= min(item['remind_days']):
            state = 'due-now'
        elif days <= max(item['remind_days']):
            state = 'due-soon'
        else:
            state = 'ok'
        rows.append(dict(id=item['id'], service=item['service'], authority=item['authority'],
                         owner=item['owner'], expires=item['expires'], days_left=days, state=state))
    rows.sort(key=lambda r: r['days_left'])
    return dict(today=today.isoformat(), items=rows,
                counts={s: sum(1 for r in rows if r['state'] == s)
                        for s in ('overdue', 'due-now', 'due-soon', 'ok')},
                note='Expiry tracking only; not regulatory acceptance or approval.')


def remind(obligations, today=None):
    """Record one idempotent console task per obligation inside its widest
    reminder window. Re-running never duplicates (idem key per expiry)."""
    report = assess(obligations, today)
    created = []
    by_id = {item['id']: item for item in obligations}
    for row in report['items']:
        if row['state'] == 'ok':
            continue
        item = by_id[row['id']]
        office.init()
        task = office.write(dict(
            project=item['service'], expert=item['owner'], mode='manual',
            title=f"Compliance expiry: {item['id']} ({row['state']}, {row['days_left']}d)",
            note=f"Authority {item['authority']}; expires {item['expires']}; "
                 f"evidence ref {item['evidence_ref']}. Verify applicability privately.",
            idem=f"compliance-{item['id']}-{item['expires']}"))
        created.append(dict(id=item['id'], task=task['task'], state=row['state']))
    return dict(reminders=created, counts=report['counts'])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=('report', 'remind'))
    p.add_argument('file', type=Path)
    p.add_argument('--today', help='ISO date override for rehearsals')
    args = p.parse_args()
    os.umask(0o077)
    obligations = load(args.file)
    today = date.fromisoformat(args.today) if args.today else None
    result = assess(obligations, today) if args.mode == 'report' else remind(obligations, today)
    print(json.dumps(result, ensure_ascii=False))
    return 2 if result.get('counts', {}).get('overdue') else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps(dict(error=str(error))), file=sys.stderr)
        sys.exit(1)
