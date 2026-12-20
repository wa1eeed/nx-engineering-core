"""Authenticated dispatch envelopes for provider assignments (NX10, D25).

The review queue packet is an assertion until it is signed. This module
wraps a packet in an HMAC-SHA256 envelope bound to issuer, audience
(provider id), issue/expiry times and a single-use nonce, and verifies
signed provider returns before they reach the queue. Secrets come from the
environment of the operator/provider machine and never enter Git:
NX_DISPATCH_SECRET signs assignments; NX_PROVIDER_SECRET signs returns.
Verification state (consumed nonces, revocations) lives in a private
SQLite file outside Core (NX_DISPATCH_DB).
"""
import argparse
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

ISSUER = 'nx-engineering-core'
MAX_TTL = 7 * 24 * 3600


def require(ok, message):
    if not ok:
        raise ValueError(message)


def secret(name):
    value = os.environ.get(name, '')
    require(len(value) >= 32, f'{name} must be set to at least 32 characters (outside Git)')
    return value.encode()


def canonical(payload):
    return json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sign(payload, key):
    return hmac.new(key, canonical(payload), hashlib.sha256).hexdigest()


def check_signature(payload, signature, key):
    require(isinstance(signature, str) and re.fullmatch(r'[0-9a-f]{64}', signature),
            'Malformed signature')
    require(hmac.compare_digest(sign(payload, key), signature), 'Signature verification failed')


def state_db(path=None):
    path = path or os.environ.get('NX_DISPATCH_DB', '')
    require(path, 'Set NX_DISPATCH_DB to a private SQLite file outside Core')
    require(Path(__file__).resolve().parents[1] not in Path(path).resolve().parents,
            'Store dispatch state outside Core')
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE IF NOT EXISTS nonces (nonce TEXT PRIMARY KEY, state TEXT, at INTEGER)')
    return db


def issue(packet, audience, ttl=3600, now=None):
    require(isinstance(packet, dict) and packet.get('schema') == 1, 'Packet schema 1 required')
    require(isinstance(audience, str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{1,60}', audience),
            'Audience must be a provider id slug')
    require(isinstance(ttl, int) and 60 <= ttl <= MAX_TTL, 'TTL must be 60s to 7d')
    now = int(time.time()) if now is None else now
    envelope = dict(schema=1, kind='assignment', issuer=ISSUER, audience=audience,
                    issued_at=now, expires_at=now + ttl, nonce=secrets.token_hex(16),
                    packet=packet)
    envelope['signature'] = sign(envelope, secret('NX_DISPATCH_SECRET'))
    return envelope


def verify(envelope, audience, consume=True, db_path=None, now=None):
    require(isinstance(envelope, dict), 'Envelope must be an object')
    signature = envelope.get('signature')
    payload = {k: v for k, v in envelope.items() if k != 'signature'}
    check_signature(payload, signature, secret('NX_DISPATCH_SECRET'))
    require(payload.get('kind') == 'assignment' and payload.get('issuer') == ISSUER
            and payload.get('schema') == 1, 'Wrong envelope kind, issuer or schema')
    require(payload.get('audience') == audience, 'Envelope audience mismatch')
    now = int(time.time()) if now is None else now
    require(payload['issued_at'] <= now < payload['expires_at'], 'Envelope expired or not yet valid')
    nonce = payload.get('nonce', '')
    require(re.fullmatch(r'[0-9a-f]{32}', nonce or ''), 'Malformed nonce')
    with closing(state_db(db_path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT state FROM nonces WHERE nonce=?', (nonce,)).fetchone()
        require(not row or row[0] not in ('consumed', 'revoked'),
                'Envelope already consumed or revoked')
        if consume:
            db.execute('INSERT OR REPLACE INTO nonces VALUES (?,?,?)', (nonce, 'consumed', now))
    return payload['packet']


def revoke(nonce, db_path=None, now=None):
    require(re.fullmatch(r'[0-9a-f]{32}', nonce or ''), 'Malformed nonce')
    with closing(state_db(db_path)) as db, db:
        db.execute('INSERT OR REPLACE INTO nonces VALUES (?,?,?)',
                   (nonce, 'revoked', int(time.time()) if now is None else now))
    return dict(nonce=nonce, state='revoked')


def sign_return(envelope, response):
    require(isinstance(envelope, dict) and envelope.get('nonce'), 'Assignment envelope required')
    payload = dict(schema=1, kind='return', nonce=envelope['nonce'],
                   audience=envelope.get('audience'), response=response)
    payload['signature'] = sign(payload, secret('NX_PROVIDER_SECRET'))
    return payload


def verify_return(envelope, signed, audience, db_path=None, now=None):
    """Verify assignment + provider return; returns the response for queue intake.
    The assignment nonce is consumed here, so a return can be accepted once."""
    require(isinstance(signed, dict), 'Signed return must be an object')
    signature = signed.get('signature')
    payload = {k: v for k, v in signed.items() if k != 'signature'}
    check_signature(payload, signature, secret('NX_PROVIDER_SECRET'))
    require(payload.get('kind') == 'return' and payload.get('schema') == 1, 'Wrong return kind or schema')
    require(payload.get('nonce') == envelope.get('nonce'), 'Return does not match assignment nonce')
    require(payload.get('audience') == audience, 'Return audience mismatch')
    verify(envelope, audience, consume=True, db_path=db_path, now=now)
    return payload['response']


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='mode', required=True)
    cmd = sub.add_parser('issue'); cmd.add_argument('packet', type=Path)
    cmd.add_argument('audience'); cmd.add_argument('--ttl', type=int, default=3600)
    cmd = sub.add_parser('verify'); cmd.add_argument('envelope', type=Path); cmd.add_argument('audience')
    cmd.add_argument('--no-consume', action='store_true')
    cmd = sub.add_parser('revoke'); cmd.add_argument('nonce')
    cmd = sub.add_parser('sign-return'); cmd.add_argument('envelope', type=Path); cmd.add_argument('response', type=Path)
    cmd = sub.add_parser('verify-return'); cmd.add_argument('envelope', type=Path)
    cmd.add_argument('signed', type=Path); cmd.add_argument('audience')
    args = p.parse_args()
    os.umask(0o077)
    read = lambda path: json.loads(path.read_text())
    if args.mode == 'issue':
        result = issue(read(args.packet), args.audience, args.ttl)
    elif args.mode == 'verify':
        result = verify(read(args.envelope), args.audience, consume=not args.no_consume)
    elif args.mode == 'revoke':
        result = revoke(args.nonce)
    elif args.mode == 'sign-return':
        result = sign_return(read(args.envelope), read(args.response))
    else:
        result = verify_return(read(args.envelope), read(args.signed), args.audience)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
        print(json.dumps(dict(error=str(error))), file=sys.stderr)
        sys.exit(1)
