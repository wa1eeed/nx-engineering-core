"""Administration proposals for experts and skills (NX14, D28).

The dashboard and MCP never edit the registry directly. An admin change is
a proposal: validated against registry rules, fingerprinted for
idempotency, previewed as a diff against a pinned base revision, and only
applied on a clean feature branch for reviewed PR merge. No direct main
write, no arbitrary files, no executable assets, no secrets.
"""
import argparse
import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECRET = re.compile(r'(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*\S+|-----BEGIN|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def slug(value):
    require(isinstance(value, str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{1,60}', value),
            'Id must be a slug')
    return value


def clean_text(value, limit, field):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit, f'{field} required (max {limit})')
    require(not SECRET.search(value), f'{field} appears to contain a secret')
    return value.strip()


def version(value):
    require(isinstance(value, str) and re.fullmatch(r'\d+\.\d+\.\d+', value), 'Version must be semver')
    return value


def load(root, name):
    return json.loads((root / 'registry' / name).read_text())


def fingerprint(proposal, base):
    raw = json.dumps(dict(proposal=proposal, base=base), sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()


def validate(proposal, base, root=ROOT):
    require(re.fullmatch(r'[0-9a-f]{7,40}', base or ''), 'Pin a base revision')
    require(isinstance(proposal, dict), 'Proposal must be an object')
    require(not SECRET.search(json.dumps(proposal)), 'Proposal appears to contain a secret')
    kind = proposal.get('kind')
    require(kind in ('expert', 'skill'), 'Kind must be expert or skill')
    ident = slug(proposal.get('id'))
    skills = {s['id']: s for s in load(root, 'skills.json')['skills']}
    if kind == 'expert':
        experts = {e['id']: e for e in load(root, 'experts.json')['experts']}
        entry = dict(id=ident, title=clean_text(proposal.get('title'), 80, 'title'),
                     version=version(proposal.get('version')),
                     instructions=f'roles/{ident}.md',
                     skills=proposal.get('skills', []), resources=proposal.get('resources', []),
                     mode='advisory',
                     evaluation=dict(scenario=clean_text((proposal.get('evaluation') or {}).get('scenario'), 300, 'evaluation.scenario'),
                                     criterion=clean_text((proposal.get('evaluation') or {}).get('criterion'), 300, 'evaluation.criterion')))
        require(isinstance(entry['skills'], list) and all(s in skills for s in entry['skills']),
                'Expert skills must reference registered skills')
        require(isinstance(entry['resources'], list) and len(entry['resources']) <= 20,
                'Resources must be a bounded list')
        existing = experts.get(ident)
        if existing and entry == existing:
            raise ValueError('Proposal is a no-op against current registry')
        if existing:
            require(entry['version'] != existing['version'], 'Changed expert must bump version')
        guide = proposal.get('guide')
        if not existing:
            clean_text(guide, 8000, 'guide (required for a new expert)')
            require(guide.startswith('---') and f'name: {ident}' in guide,
                    'New role guide needs frontmatter with matching name')
        return dict(kind=kind, id=ident, entry=entry, guide=guide, is_new=not existing,
                    fingerprint=fingerprint(proposal, base), base=base)
    entry = dict(id=ident, scope=proposal.get('scope'), status=proposal.get('status'),
                 sectors=proposal.get('sectors', []), projects=proposal.get('projects', []),
                 origin=proposal.get('origin', 'nx'), version=version(proposal.get('version')))
    require(entry['scope'] in ('global', 'sector', 'project', 'experimental'), 'Invalid skill scope')
    require(entry['status'] in ('draft', 'active', 'retired', 'experimental'), 'Invalid skill status')
    require(entry['origin'] in ('nx', 'upstream', 'adapted'), 'Invalid skill origin')
    for field in ('sectors', 'projects'):
        require(isinstance(entry[field], list) and all(isinstance(v, str) for v in entry[field]),
                f'{field} must be a list of strings')
    existing = skills.get(ident)
    if existing and entry == existing:
        raise ValueError('Proposal is a no-op against current registry')
    if existing:
        require(entry['version'] != existing['version'], 'Changed skill must bump version')
        if (existing['scope'] == 'experimental' and entry['scope'] != 'experimental') or (existing['status'] == 'experimental' and entry['status'] == 'active'):
            require(proposal.get('owner_approval'), 'Promoting an experimental skill needs owner approval reference')
    if entry['status'] == 'active':
        require((root / 'skills' / ident / 'SKILL.md').is_file(),
                'Active skill needs skills/<id>/SKILL.md in the same reviewed change')
    return dict(kind=kind, id=ident, entry=entry, guide=None, is_new=not existing,
                fingerprint=fingerprint(proposal, base), base=base)


def preview(validated, root=ROOT):
    name = 'experts.json' if validated['kind'] == 'expert' else 'skills.json'
    key = 'experts' if validated['kind'] == 'expert' else 'skills'
    data = load(root, name)
    items = [e for e in data[key] if e['id'] != validated['id']] + [validated['entry']]
    items.sort(key=lambda e: e['id']) if validated['is_new'] else None
    if not validated['is_new']:
        items = [validated['entry'] if e['id'] == validated['id'] else e for e in data[key]]
    updated = dict(data, **{key: items})
    before = json.dumps(data, indent=2, ensure_ascii=False).splitlines(keepends=True)
    after = json.dumps(updated, indent=2, ensure_ascii=False).splitlines(keepends=True)
    diff = ''.join(difflib.unified_diff(before, after, f'a/registry/{name}', f'b/registry/{name}'))
    files = [f'registry/{name}']
    if validated['guide']:
        files.append(f"roles/{validated['id']}.md")
        diff += f"\n--- /dev/null\n+++ b/roles/{validated['id']}.md\n" + ''.join(
            '+' + line + '\n' for line in validated['guide'].splitlines())
    return dict(fingerprint=validated['fingerprint'], base=validated['base'],
                kind=validated['kind'], id=validated['id'], is_new=validated['is_new'],
                files=files, diff=diff, merge_requires='reviewed PR with owner approval',
                direct_main_write=False)


def apply(validated, root=ROOT):
    branch = subprocess.run(['git', '-C', str(root), 'branch', '--show-current'],
                            capture_output=True, text=True).stdout.strip()
    require(branch and branch != 'main', 'Apply only on a feature branch, never main')
    status = subprocess.run(['git', '-C', str(root), 'status', '--porcelain'],
                            capture_output=True, text=True).stdout.strip()
    require(not status, 'Working tree must be clean before applying a proposal')
    result = preview(validated, root)
    name = 'experts.json' if validated['kind'] == 'expert' else 'skills.json'
    key = 'experts' if validated['kind'] == 'expert' else 'skills'
    data = load(root, name)
    if validated['is_new']:
        data[key].append(validated['entry'])
    else:
        data[key] = [validated['entry'] if e['id'] == validated['id'] else e for e in data[key]]
    (root / 'registry' / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    if validated['guide']:
        (root / 'roles' / f"{validated['id']}.md").write_text(validated['guide'])
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=('validate', 'apply'))
    p.add_argument('proposal', type=Path)
    p.add_argument('--base', required=True)
    args = p.parse_args()
    proposal = json.loads(args.proposal.read_text())
    validated = validate(proposal, args.base)
    result = preview(validated) if args.mode == 'validate' else apply(validated)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps(dict(error=str(error))), file=sys.stderr)
        sys.exit(1)
