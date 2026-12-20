"""Provider budget caps and spend ledger (NX12, D27).

Caps come from NX_BUDGETS, a JSON object keyed by provider id:
{"advisor": {"daily_usd": 5, "per_request_usd": 0.5,
             "input_usd_per_1k": 0.003, "output_usd_per_1k": 0.015}}
A provider without a budget entry is denied (deny by default). Cost is
reserved at the estimated ceiling before the call and settled with the
provider-reported usage when available; unknown usage settles at the
reservation, never at zero. The ledger lives in the office SQLite journal
database so console and MCP report the same spend.
"""
import json
import os
import sqlite3
import time
from contextlib import closing


def require(ok, message):
    if not ok:
        raise ValueError(message)


def budgets():
    raw = json.loads(os.getenv('NX_BUDGETS', '{}'))
    require(isinstance(raw, dict), 'NX_BUDGETS must be a JSON object')
    for provider, spec in raw.items():
        require(isinstance(spec, dict), f'Budget for {provider} must be an object')
        for field in ('daily_usd', 'per_request_usd', 'input_usd_per_1k', 'output_usd_per_1k'):
            value = spec.get(field)
            require(isinstance(value, (int, float)) and value > 0,
                    f'Budget {provider}.{field} must be a positive number')
    return raw


def estimate_usd(spec, prompt_chars, max_output_tokens):
    input_tokens = max(1, prompt_chars // 4)
    return (input_tokens * spec['input_usd_per_1k']
            + max_output_tokens * spec['output_usd_per_1k']) / 1000


def _ledger(db):
    db.execute('CREATE TABLE IF NOT EXISTS spend (id INTEGER PRIMARY KEY AUTOINCREMENT, '
               'provider TEXT, day TEXT, reserved REAL, settled REAL, state TEXT, at INTEGER)')


def spent_today(db, provider, day=None):
    _ledger(db)
    day = day or time.strftime('%Y-%m-%d', time.gmtime())
    row = db.execute("SELECT COALESCE(SUM(COALESCE(settled, reserved)),0) FROM spend "
                     "WHERE provider=? AND day=? AND state IN ('reserved','settled')",
                     (provider, day)).fetchone()
    return round(row[0], 6)


def reserve(db, provider, prompt_chars, max_output_tokens, day=None):
    spec = budgets().get(provider)
    require(spec, f'No budget configured for provider {provider}; denied by default')
    amount = estimate_usd(spec, prompt_chars, max_output_tokens)
    require(amount <= spec['per_request_usd'],
            f'Estimated ${amount:.4f} exceeds per-request cap ${spec["per_request_usd"]}')
    day = day or time.strftime('%Y-%m-%d', time.gmtime())
    with db:
        db.execute('BEGIN IMMEDIATE')
        _ledger(db)
        require(spent_today(db, provider, day) + amount <= spec['daily_usd'],
                f'Daily budget cap ${spec["daily_usd"]} would be exceeded for {provider}')
        cursor = db.execute('INSERT INTO spend(provider,day,reserved,settled,state,at) '
                            'VALUES (?,?,?,NULL,?,?)',
                            (provider, day, amount, 'reserved', int(time.time())))
    return cursor.lastrowid, round(amount, 6)


def settle(db, reservation_id, provider, usage=None):
    spec = budgets().get(provider, {})
    with db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT reserved FROM spend WHERE id=? AND state=?',
                         (reservation_id, 'reserved')).fetchone()
        require(row, 'Unknown or already settled reservation')
        if usage and spec:
            actual = (usage.get('prompt_tokens', 0) * spec['input_usd_per_1k']
                      + usage.get('completion_tokens', 0) * spec['output_usd_per_1k']) / 1000
            settled = round(min(actual, row[0]) if actual > 0 else row[0], 6)
        else:
            settled = row[0]  # unknown usage settles at the reservation, never zero
        db.execute("UPDATE spend SET settled=?, state='settled' WHERE id=?", (settled, reservation_id))
    return settled


def release(db, reservation_id):
    """Release a reservation only when the provider call provably never ran."""
    with db:
        db.execute("UPDATE spend SET state='released' WHERE id=? AND state='reserved'",
                   (reservation_id,))


def report(db):
    result = {}
    for provider, spec in budgets().items():
        result[provider] = dict(daily_usd=spec['daily_usd'],
                                per_request_usd=spec['per_request_usd'],
                                spent_today_usd=spent_today(db, provider))
    return result
