"""Versioned owner proposals; runtime instructions remain Git-authoritative."""
import hashlib
import json
import re
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def source_hash(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def load_guides(root=ROOT):
    return json.loads((root/'registry/expert-guides-ar.json').read_text())['guides']


def global_policy(root=ROOT):
    return json.loads((root/'registry/expert-operating-policy.json').read_text())


def enrich(role, text, translations, policy):
    entry=translations.get(role['id'], {})
    digest=source_hash(text)
    current=entry.get('source_sha256')==digest
    return dict(role, guide=text, guide_ar=entry.get('arabic',''),
                guide_hash=digest, translation_current=current,
                policy_en=policy['english'], policy_ar=policy['arabic'],
                policy_hash=source_hash(policy['english']))


def init(db):
    db.execute('CREATE TABLE IF NOT EXISTS expert_guide_proposals (id TEXT PRIMARY KEY, body TEXT NOT NULL)')


def items(db, accepted_only=False):
    rows=[json.loads(r[0]) for r in db.execute('SELECT body FROM expert_guide_proposals ORDER BY rowid DESC')]
    return [r for r in rows if r['status']=='accepted-for-pr'] if accepted_only else rows


def require(ok, message):
    if not ok:
        raise ValueError(message)


def field(data, key, max_len):
    value=data.get(key)
    require(isinstance(value,str) and 0<len(value.strip())<=max_len, 'invalid '+key)
    return value.strip()


def change(db, data, roles):
    action=data.get('action')
    if action=='create':
        ident=field(data,'expert',80)
        require(ident in roles, 'unknown expert')
        role=roles[ident]
        require(data.get('base_hash')==role['guide_hash'] and data.get('base_policy_hash')==role['policy_hash'],
                'instructions changed; reload before editing')
        en=field(data,'english',18000); ar=field(data,'arabic',18000)
        require(bool(re.search('[\u0600-\u06ff]',ar)), 'Arabic text is required')
        reason=field(data,'reason',1600)
        require(en!=role['guide'].strip() or ar!=role['guide_ar'].strip(), 'no changes')
        # Never interpret or activate authored text. Keep it private until reviewed in Git.
        item=dict(id=str(uuid.uuid4()),expert=ident,base_hash=role['guide_hash'],base_policy_hash=role['policy_hash'],
                  base_version=role['version'],english=en,arabic=ar,reason=reason,
                  status='draft',stamp=int(time.time()*1000))
        db.execute('INSERT INTO expert_guide_proposals VALUES(?,?)',(item['id'],json.dumps(item,ensure_ascii=False)))
        return item
    require(action in ('accept','dismiss'), 'unknown action')
    ident=field(data,'id',80)
    row=db.execute('SELECT body FROM expert_guide_proposals WHERE id=?',(ident,)).fetchone()
    require(row is not None,'unknown proposal')
    item=json.loads(row[0])
    require(item['status']=='draft','proposal already reviewed')
    if action=='accept':
        role=roles.get(item['expert'])
        require(role and item['base_hash']==role['guide_hash'] and item['base_policy_hash']==role['policy_hash'],
                'base changed; create a new proposal')
        require(data.get('confirmed') is True, 'confirm equivalent reviewed bilingual text')
    item.update(status='accepted-for-pr' if action=='accept' else 'dismissed',reviewed_at=int(time.time()*1000))
    db.execute('UPDATE expert_guide_proposals SET body=? WHERE id=?',(json.dumps(item,ensure_ascii=False),ident))
    return item
