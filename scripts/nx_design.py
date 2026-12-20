"""Read-only, offline design review queue. No external code is loaded."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "registry"


def shortlist(scope, role=None):
    rows = json.loads((ROOT / "design-sources.json").read_text())
    return [r for r in rows if r["scope"] == scope and
            (role is None or role in r["roles"])]

# Selection is a review requirement, not permission to install code or buy a license.
DESIGN_ROLES = frozenset(('ui-ux-designer','creative-director','enterprise-ux','mobile-ux',
                         'landing-designer','design-system-engineer','motion-designer',
                         'frontend-engineer','design-reviewer'))
FLOW_SCOPES = {'office': ('office','web'), 'enterprise': ('web','office'),
               'mobile': ('mobile',), 'landing': ('marketing','web'), 'journey': ('web',)}
ADOPTABLE = frozenset(('adapted','pilot','optional','alternative'))
DECISIONS = ('applied','reference','not-applicable','deferred')


def selection_policy(flow, role, matches=()):
    """Freeze a role- and workload-specific shortlist for a new managed assignment."""
    if role not in DESIGN_ROLES:
        return None
    scopes = list(FLOW_SCOPES.get(flow,('web',)))
    # A mobile request is native-safe by default. Web UI requires explicit compatibility evaluation.
    for match in (() if flow=='mobile' else matches):
        for scope in FLOW_SCOPES.get(match.get('flow'),()):
            if scope not in scopes:
                scopes.append(scope)
    rows = json.loads((ROOT/'design-sources.json').read_text())
    candidates = [{k:r[k] for k in ('name','url','scope','status','licenseHint','guidance')}
                  for scope in scopes for r in rows if r['scope']==scope and role in r['roles'] and r['status']!='hold']
    return dict(version=1,required=True,scopes=scopes,candidates=candidates,
                instruction='Evaluate relevant registered candidates and existing approved project components. '
                'Do not wait for the owner to name a library. Report design_review before done. '
                'Only adopt compatible licensed components; reference is not implementation. '
                'Verify exact revision, component rights and evidence; never install paid or held sources without approval.')


def validate_selection(policy, report):
    """Validate the evidence contract; actual licensing and rendered evidence need review."""
    def require(ok):
        if not ok:
            raise ValueError('design_review missing or invalid')
    def text(item, key, maximum):
        value=item.get(key)
        require(isinstance(value,str) and 0<len(value.strip())<=maximum)
        return value.strip()
    require(isinstance(report,dict))
    reason=text(report,'selection_reason',1000)
    evidence=text(report,'project_evidence',1000)
    items=report.get('considered')
    require(isinstance(items,list) and len(items)<=20)
    candidates={c['name']:c for c in policy['candidates']}
    require(not candidates or bool(items))
    seen=set()
    clean=[]
    for item in items:
        require(isinstance(item,dict))
        name=text(item,'source',150)
        require(name in candidates and name not in seen)
        seen.add(name)
        decision=item.get('decision')
        require(decision in DECISIONS)
        row=dict(source=name,decision=decision,reason=text(item,'reason',500))
        if decision=='applied':
            require(candidates[name]['status'] in ADOPTABLE)
            for key in ('component','revision','license','implementation_evidence'):
                row[key]=text(item,key,400)
            require(row['license'].lower() not in ('unknown','pro','unverified','pending','n/a'))
        clean.append(row)
    return dict(selection_reason=reason,project_evidence=evidence,considered=clean)


DESIGN_REVIEW_SCHEMA = dict(type='object',required=['selection_reason','project_evidence','considered'],
    properties=dict(selection_reason=dict(type='string',description='Why this design and component selection fit the project.'),
        project_evidence=dict(type='string',description='Relevant existing design, spec, code, PR or rendered check.'),
        considered=dict(type='array',maxItems=20,items=dict(type='object',required=['source','decision','reason'],
            properties=dict(source=dict(type='string'),decision=dict(type='string',enum=list(DECISIONS)),
                reason=dict(type='string'),component=dict(type='string'),revision=dict(type='string'),
                license=dict(type='string'),implementation_evidence=dict(type='string'))))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scope", choices=["web", "office", "media", "marketing", "mobile"])
    parser.add_argument("role", nargs="?")
    args = parser.parse_args()
    print(json.dumps(shortlist(args.scope, args.role), indent=2))
