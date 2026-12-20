"""Office journal backup/restore rehearsal (NX21, D33).

Online SQLite backup with integrity verification, restore to an isolated
path (never overwriting a live journal), and a measured rehearsal that
proves journal rows survive backup -> restore. Backups contain operator
records: keep them private, outside Core, with restricted permissions.
"""
import argparse
import hashlib
import json
import os
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def private_path(path, must_exist=False):
    path = Path(path)
    require(ROOT not in path.resolve().parents and path.resolve() != ROOT,
            'Keep journal backups outside Core')
    if must_exist:
        require(path.is_file(), f'Not found: {path}')
    return path


def journal_stats(path):
    with closing(sqlite3.connect(f'file:{path}?mode=ro', uri=True)) as db:
        integrity = db.execute('PRAGMA integrity_check').fetchone()[0]
        require(integrity == 'ok', f'Integrity check failed: {integrity}')
        tables = {r[0] for r in db.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        stats = {}
        for table in ('journal', 'scans', 'spend'):
            if table in tables:
                stats[table] = db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
        digest = hashlib.sha256()
        if 'journal' in tables:
            for (body,) in db.execute('SELECT body FROM journal ORDER BY id'):
                digest.update(body.encode())
        stats['journal_sha256'] = digest.hexdigest()
        return stats


def backup(source, destination):
    source = private_path(source, must_exist=True)
    destination = private_path(destination)
    require(not destination.exists(), 'Refusing to overwrite an existing backup')
    destination.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with closing(sqlite3.connect(f'file:{source}?mode=ro', uri=True)) as src, \
            closing(sqlite3.connect(destination)) as dst:
        src.backup(dst)
    os.chmod(destination, 0o600)
    return dict(backup=str(destination), stats=journal_stats(destination),
                elapsed_ms=int((time.monotonic() - started) * 1000))


def restore(backup_file, destination):
    backup_file = private_path(backup_file, must_exist=True)
    destination = private_path(destination)
    require(not destination.exists(),
            'Refusing to overwrite an existing journal; restore to an isolated path first')
    expected = journal_stats(backup_file)
    destination.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with closing(sqlite3.connect(f'file:{backup_file}?mode=ro', uri=True)) as src, \
            closing(sqlite3.connect(destination)) as dst:
        src.backup(dst)
    os.chmod(destination, 0o600)
    actual = journal_stats(destination)
    require(actual == expected, 'Restored journal does not match backup')
    return dict(restored=str(destination), stats=actual,
                elapsed_ms=int((time.monotonic() - started) * 1000))


def rehearse(source, workdir):
    workdir = private_path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime('%Y%m%d%H%M%S', time.gmtime())
    made = backup(source, workdir / f'office-{stamp}.sqlite')
    restored = restore(made['backup'], workdir / f'restored-{stamp}.sqlite')
    require(made['stats'] == restored['stats'], 'Rehearsal mismatch')
    return dict(rehearsal='passed', backup=made, restore=restored,
                note='Isolated restore verified; production cutover still needs owner decision.')


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='mode', required=True)
    for mode in ('backup', 'restore', 'rehearse'):
        cmd = sub.add_parser(mode)
        cmd.add_argument('source')
        cmd.add_argument('destination')
    args = p.parse_args()
    os.umask(0o077)
    result = {'backup': backup, 'restore': restore, 'rehearse': rehearse}[args.mode](
        args.source, args.destination)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
        print(json.dumps(dict(error=str(error))), file=sys.stderr)
        sys.exit(1)
