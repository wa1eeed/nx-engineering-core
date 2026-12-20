"""Blind expert evaluations (NX16, D30).

Each registered expert carries a calibration scenario and criterion. This
harness issues blind assignments (the reviewer sees a case id, scenario
and criterion, never the provider or model), records scored outcomes in a
private SQLite ledger outside Core, and aggregates first-pass acceptance,
rework and evidence coverage per expert/provider. Raw outputs are hashed,
never stored. A provider cannot review its own run.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def experts(root=ROOT):
    return {e['id']: e for e in json.loads((root / 'registry/experts.json').read_text())['experts']}


def db(path=None):
    path = path or os.environ.get('NX_EVAL_DB', '')
    require(path, 'Set NX_EVAL_DB to a private SQLite file outside Core')
    require(ROOT not in Path(path).resolve().parents, 'Store evaluations outside Core')
    conn = sqlite3.connect(path)
    conn.execute('CREATE TABLE IF NOT EXISTS runs (case_id TEXT PRIMARY KEY, expert TEXT, '
                 'provider TEXT, output_hash TEXT, state TEXT, first_pass INTEGER, '
                 'rework INTEGER, evidence REAL, reviewer TEXT, at INTEGER)')
    return conn


def assign(expert_id, provider, root=ROOT, db_path=None):
    expert = experts(root).get(expert_id)
    require(expert, 'Unknown expert')
    require(isinstance(provider, str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{1,60}', provider),
            'Provider must be a slug')
    case_id = 'case-' + secrets.token_hex(8)
    with closing(db(db_path)) as conn, conn:
        conn.execute('INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?)',
                     (case_id, expert_id, provider, None, 'assigned', None, None, None, None,
                      int(time.time())))
    # Blind brief: no provider identity, no expected answer beyond criterion.
    return dict(case_id=case_id, expert=expert_id,
                scenario=expert['evaluation']['scenario'],
                criterion=expert['evaluation']['criterion'],
                instruction='Produce the work product for this scenario. '
                            'Cite evidence locations and unknowns. No external actions.')


def submit(case_id, output, db_path=None):
    require(isinstance(output, str) and 0 < len(output) <= 100000, 'Output required (max 100k)')
    digest = hashlib.sha256(output.encode()).hexdigest()
    with closing(db(db_path)) as conn, conn:
        cursor = conn.execute("UPDATE runs SET output_hash=?, state='submitted' "
                              "WHERE case_id=? AND state='assigned'", (digest, case_id))
        require(cursor.rowcount == 1, 'Unknown or already submitted case')
    return dict(case_id=case_id, output_hash=digest, state='submitted')


def score(case_id, reviewer, first_pass, rework, evidence, db_path=None):
    require(isinstance(first_pass, bool), 'first_pass must be boolean')
    require(isinstance(rework, int) and 0 <= rework <= 20, 'rework must be 0-20')
    require(isinstance(evidence, (int, float)) and 0 <= evidence <= 1, 'evidence must be 0-1')
    with closing(db(db_path)) as conn, conn:
        row = conn.execute('SELECT provider, state FROM runs WHERE case_id=?', (case_id,)).fetchone()
        require(row and row[1] == 'submitted', 'Case must be submitted before scoring')
        require(reviewer != row[0], 'Provider cannot review its own run (blind separation)')
        conn.execute("UPDATE runs SET state='scored', first_pass=?, rework=?, evidence=?, "
                     'reviewer=? WHERE case_id=?',
                     (int(first_pass), rework, float(evidence), reviewer, case_id))
    return dict(case_id=case_id, state='scored')


def report(db_path=None):
    with closing(db(db_path)) as conn:
        rows = conn.execute("SELECT expert, provider, COUNT(*), AVG(first_pass), AVG(rework), "
                            "AVG(evidence) FROM runs WHERE state='scored' "
                            'GROUP BY expert, provider ORDER BY expert, provider').fetchall()
        pending = conn.execute("SELECT COUNT(*) FROM runs WHERE state!='scored'").fetchone()[0]
    return dict(scored=[dict(expert=r[0], provider=r[1], runs=r[2],
                             first_pass_rate=round(r[3], 3), avg_rework=round(r[4], 2),
                             avg_evidence=round(r[5], 3)) for r in rows],
                pending=pending,
                note='Calibration evidence only; small samples do not rank providers.')


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='mode', required=True)
    cmd = sub.add_parser('assign'); cmd.add_argument('expert'); cmd.add_argument('provider')
    cmd = sub.add_parser('submit'); cmd.add_argument('case_id'); cmd.add_argument('output_file', type=Path)
    cmd = sub.add_parser('score'); cmd.add_argument('case_id'); cmd.add_argument('reviewer')
    cmd.add_argument('--first-pass', action='store_true'); cmd.add_argument('--rework', type=int, default=0)
    cmd.add_argument('--evidence', type=float, required=True)
    sub.add_parser('report')
    args = p.parse_args()
    os.umask(0o077)
    if args.mode == 'assign':
        result = assign(args.expert, args.provider)
    elif args.mode == 'submit':
        result = submit(args.case_id, args.output_file.read_text())
    elif args.mode == 'score':
        result = score(args.case_id, args.reviewer, args.first_pass, args.rework, args.evidence)
    else:
        result = report()
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
        print(json.dumps(dict(error=str(error))), file=sys.stderr)
        sys.exit(1)
