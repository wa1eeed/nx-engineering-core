"""Offline team planning. No model calls or permission grants."""
import json
import sys
from pathlib import Path
from nx_catalog import resolve, slug, list_of_slugs, CatalogError

ROOT = Path(__file__).resolve().parents[1]


def team(selection, root=ROOT):
    data = json.loads((root/'registry/experts.json').read_text())
    resources = json.loads((root/'registry/resources.json').read_text())
    available = {x['id'] for x in selection['skills']}
    seen = set()
    if data.get('schema') != 1:
        raise CatalogError('Unknown team schema')
    for ref in resources.values():
        if ref['status'] not in ('candidate','adapted') or not ref['url'].startswith('https://github.com/'):
            raise CatalogError('Unsupported reference')
    for role in data['experts']:
        name = role['id']
        if not slug(name) or name in seen or role['instructions'] != f'roles/{name}.md':
            raise CatalogError('Invalid role identity')
        seen.add(name)
        source = root/role['instructions']
        if source.is_symlink() or not source.is_file() or f'name: {name}' not in source.read_text().splitlines():
            raise CatalogError('Missing or mismatched role')
        for field, allowed in [('skills',available),('resources',set(resources))]:
            if not list_of_slugs(role[field]) or not set(role[field]) <= allowed:
                raise CatalogError(f'{name} invalid {field}')
        if role['mode'] not in ('advisory','propose-edits') or not all(role['evaluation'].get(k) for k in ('scenario','criterion')):
            raise CatalogError('Incomplete role')
        role['instructions'] = '.nx/'+role['instructions']
    if seen != {p.stem for p in (root/'roles').glob('*.md')}:
        raise CatalogError('Registry mismatch')
    data['resources'] = resources
    return data


def plan(profile, task):
    selection = resolve(profile)
    roster = team(selection)
    ids = {r['id'] for r in roster['experts']}
    stages = json.loads((ROOT/'registry/workflows.json').read_text())[task]
    if any(not stage or not set(stage) <= ids for stage in stages):
        raise CatalogError('Missing participants')
    return dict(profile=profile, task=task, stages=stages, execution='plan-only',
                skills=[x['id'] for x in selection['skills']])


if __name__ == '__main__':
    print(json.dumps(plan(*sys.argv[1:]), indent=2))
