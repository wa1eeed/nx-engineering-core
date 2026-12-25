"""Provider-neutral acceptance contracts. Validate evidence, not truth by assertion.

No model calls, URL fetches, deploys, external permission grants or secret reads.
Only a versioned managed task opts into the contract. A structured report is
an attestation; validation never asserts independent observation by NX.
"""
import re
from urllib.parse import urlsplit

from nx_service import normalize

VERSION = 2
AUTO_STANDARDS = (
 'D80: classify first (company/personal/product/admin/landing/platform, brand, audience, goal, governing identity); no classification, no execution',
 'D80 identity scope: NX blue/Tajawal/logo/admin sources only on NX/company surfaces; personal/independent projects get independent identity from person/brand/goal/audience',
 'D80 sources fit project type and are actually applied with license/revision evidence in code and rendered surface; named-not-applied is a defect',
 'D80 creativity: two genuinely different directions compared, strongest merged; owner reference is the quality bar',
 'D80 professional complete work across all surfaces/locales/states; fast/partial, placeholders, homepage-only = incomplete',
 'D80 anti-partial/anti-flattery audit before done; no stronger words than evidence; limits stated before promises',
 'D80 evidence: exact surface/selectors, rendered before/after, measurable numbers, deployed-artifact check; owner visual judgment is acceptance',
 'D80 documentation in same change; deferred documented as deferred, never done; stale contradicting instructions removed',
 'D80 visible progress claim/progress/finish; experts are roles of the connected executor, never claimed as independent team/review that did not happen',
 'D80 independence/fit gate pre-merge for design work; cybersecurity deferred only where owner explicitly deferred it',
 'Owner writes one sentence; these standards auto-carry in every service-request brief',
)
DESIGN_FLOWS = frozenset(('journey', 'enterprise', 'mobile', 'landing', 'office'))
ENVIRONMENTS = ('local', 'preview', 'staging', 'production')
ASSET_TYPES = ('design','component','engine','module','workflow','architecture','feature')
PLANNERS = frozenset(('technical-lead', 'product-manager', 'software-architect'))
DESIGN_PLANNERS = frozenset(('creative-director', 'ui-ux-designer', 'mobile-ux',
    'enterprise-ux', 'landing-designer', 'motion-designer', 'design-system-engineer'))


def require(ok, message):
    if not ok:
        raise ValueError('acceptance: ' + message)


def bounded(item, key, maximum=500):
    value = item.get(key)
    require(isinstance(value, str) and 0 < len(value.strip()) <= maximum,
            key + ' is required')
    return value.strip()


def safe_url(value):
    require(isinstance(value, str) and 0 < len(value) <= 500, 'invalid target URL')
    parsed = urlsplit(value)
    require(parsed.scheme in ('http', 'https') and parsed.hostname and
            not parsed.username and not parsed.password and not parsed.query and not parsed.fragment and
            not re.search(r'\s|[\\]', value), 'URL must be an HTTP(S) surface without credentials, query or fragment')
    return value.rstrip('/')


def request_target(data, flow, title, brief):
    """Explicit targets are frozen. A release signal is a review gate, not authority."""
    target = {}
    if data.get('reuse_source'):
        target['reuse_source']=data['reuse_source']
    if data.get('surface_hint'):
        target['surface_hint'] = bounded(data, 'surface_hint', 300)
    if data.get('target_url'):
        target['url'] = safe_url(data['target_url'])
    env = data.get('target_environment')
    if env:
        require(env in ENVIRONMENTS, 'invalid target environment')
        target['environment'] = env
    if 'deployment_required' in data:
        require(type(data['deployment_required']) is bool, 'deployment_required must be boolean')
        needed = data['deployment_required']
        reason = 'owner-request' if needed else 'owner-pre-deploy-only'
    else:
        # A request to write/review a release plan is not live execution.
        raw = normalize(title + ' ' + brief)
        heading = normalize(title).strip()
        predeploy_only = any(word in raw for word in (
            'plan only', 'review only', 'do not deploy', 'never deploy', 'no deployment',
            'لا تنشر', 'دون نشر', 'بدون نشر', 'مراجعه فقط', 'خطه فقط'))
        planning = bool(re.match(r'^(?:plan|review|audit|assess|check|draft|evaluate|compare|recommend|outline)\b',heading)
                        or heading.startswith(('خطه','مراجعه','تقييم','تدقيق','دراسه','اقتراح','استشاره','مقارنه','تصور')))
        design = flow in DESIGN_FLOWS
        needed = (flow == 'release' or design) and not predeploy_only and not planning and env not in ('local','preview')
        reason = ('inferred-release-context' if flow=='release' else 'inferred-design-delivery') if needed else 'not-requested'
    if needed:
        require(env not in ('local', 'preview'), 'a deployment gate needs a staging or production target')
    return dict(target=target, deployment_required=needed, deployment_reason=reason)


def build_brief(row, routing, target):
    design = row['flow'] in DESIGN_FLOWS or any(m['flow'] in DESIGN_FLOWS for m in routing['matches'])
    design = design or any(s in ('frontend', 'واجه') for m in routing['matches'] for s in m['signals'])
    role = row['expert']
    checks = []

    def check(ident, instruction, conditional=False):
        checks.append(dict(id=ident, instruction=instruction, allow_not_applicable=conditional))

    check('target-context', 'Inspect the linked repository and project context at a real commit. Identify the exact requested page, screen, route, API, workflow, document or infrastructure surface; distinguish source/reference from target. Cite actual paths and observable behavior. If missing, ambiguous or mismatched, block and ask a specific clarification before editing.')
    check('auto-standards', 'Auto-carried acceptance standards apply without owner repetition: ' + '; '.join(AUTO_STANDARDS) + '. Report compliance or explicit deviation with reason.')
    check('request-fit', 'Translate the owner outcome into observable acceptance criteria; report how this role satisfies them, boundaries, and unresolved questions. Do not silently substitute a different surface, environment or task.')
    check('resource-selection', 'Select applicable registered skills, project patterns and technical resources for this role and objective. Explain the chosen approach, relevant considered alternatives, compatibility, rights/security and evidence; avoid unnecessary dependencies or unapproved reuse.')
    check('baseline-preservation', 'Identify the actual known project baseline revision, relevant current behavior, existing design or technical contracts, and what must remain unchanged. For new projects identify absence of an existing baseline and explicit assumptions. Compare the requested outcome with this baseline; provide observed evidence of preservation or block the material regression.')
    check('quality-improvement', 'Give concrete role-appropriate evidence of improvement against the baseline or accepted no-change outcome, including prior and candidate measurements/findings where applicable. Do not claim subjective polish or successful implementation from a green build alone; disclose unmeasured or failed criteria.')
    if target['target'].get('reuse_source'):
        source=target['target']['reuse_source']
        check('asset-origin', 'Inspect the exact authorized read-only source '+source['repo']+' and named '+source['asset_type']+' at a full revision. Cite original paths and dependencies, source rights and behavior. Do not edit the source or copy secrets/data. Block if the asset or source permissions cannot be verified.')
        check('asset-adaptation', 'Explain direct reuse, compatible adaptation, a shared versioned asset or why reuse is unsuitable. Preserve the owner-requested characteristics; for design compare visual structure and interactions while applying target branding; for logic preserve intended semantics, auth, tenancy, contracts and error paths. Cite receiving paths and observations. No unrelated rewrite.')

    if row['flow']=='project-intelligence':
        check('project-inventory', 'Read-only discovery: record repo-linked, revision-bound context across architecture, workflows, data/tenancy, interfaces, design, operations, tests, local instructions, reusable assets and unknowns. Cite observed paths or mark unknown. Do not change code, deploy, expose secrets or claim independent verification.')
    check('strict-commitments', 'D80 constitution (every MCP connector, every project): classify first, identity-scope separation, sources fit type and actually applied, anti-partial audit; assignment roster is precise and visible — state who works on what; no required expert (design/frontend/motion/enterprise/security/database/release/MCP/mobile/landing per task signals) is silently omitted, and any omission is disclosed with reason before work starts; progress updates at every step so activity is never frozen; no live design completion claim before deployed visual evidence the owner can see where applicable; measurable acceptance + reference screenshots before design work; central-repo instructions literally; explicit limits before promises; fix breakages first. Preserve target identity; NX identity only on NX/company surfaces, independent identity elsewhere.')
    check('measurable-precision', 'D67 gate for every expert: report measured role-appropriate criteria, not adjectives. For visual work: exact surface/selectors used; WCAG AA contrast ratios (>=4.5:1 normal, >=3:1 large/UI) for every text/button/hero/badge/table state; zero !important and no generic rule overriding component surfaces (consolidate, never stack layers); RTL at 390px and desktop with no horizontal overflow, squeezed/vertical text, or page chrome inside modals; automated fail-on-break checks green plus rendered before/after for visual work; independent review is mandatory for strict managed work; legacy self-review must be disclosed. Failed/unmeasured criterion means blocked/disclosed, never done.')
    if role in PLANNERS:
        check('acceptance-scenarios', 'Record concrete success and failure scenarios, mapping to the actual surface, and dependencies/review owners.')
    if role in DESIGN_PLANNERS or (role in PLANNERS and design):
        check('design-direction', 'Inspect the target and approved design system/reference; map layout, identity, typography, components, RTL, responsive and accessibility requirements to this task. Record actual project evidence, not generic recommendations.')
    if role in ('frontend-engineer', 'backend-engineer'):
        check('change-evidence', 'Cite exact changed paths, reviewed diff/PR or explain verified no-change outcome. Distinguish a proposed edit from an applied change.')
        check('functional-verification', 'Record commands/scenarios actually executed and results on the candidate revision; include negative/error paths.')
        check('non-regression', 'Run impacted existing behavior checks and report actual results. Cite what was tested beyond the change, including relevant interactions or integration.')
    if role == 'qa-engineer':
        check('functional-verification', 'Execute the owner acceptance scenarios against the actual candidate, capture expected and observed results, including error/negative paths.')
        check('non-regression', 'Exercise affected unchanged behavior, record commands/scenarios and actual results. A green build alone is not acceptance.')
    if role == 'code-reviewer':
        check('review-evidence', 'Review the actual candidate diff, scope and earlier tests; cite paths, findings and resolved blockers. Distinguish your observed checks from prior reports.')
        check('non-regression', 'Review evidence that affected unchanged functionality is preserved; identify uncovered risks rather than blanket approval.')
    if role == 'documentation-engineer':
        check('doc-traceability', 'Verify accurate project-specific documentation and changed paths for the real implementation or review; keep general reusable learning separate. Review and report learning.')
    if role == 'devops-engineer':
        check('release-readiness', 'Validate release plan, staging checks, safe rollback, recovery criteria and maintenance/data-write controls as applicable. No deploy authority.')
        check('artifact-provenance', 'Identify exact build/source revision, evidence and intended environment. Record ready for approval separately from deployed and verified.')
    specialist = {
        'database-engineer': 'Inspect the real schema/query/migration scope and cite safety, data integrity, compatibility and rollback considerations.',
        'cybersecurity-engineer': 'Inspect the actual authorization/data/security boundary and applicable controls, evidence or approved non-destructive checks; report unresolved risks.',
        'mcp-architect': 'Inspect actual tool contracts, authentication, scopes, side effects and compatibility with the target client; cite evidence and failure paths.',
        'government-integration-specialist': 'Map applicable verified official requirements to the actual integration/testing scope; separate evidence from formal regulatory approval.',
    }.get(role)
    if specialist:
        check('specialist-review', specialist)
    requires_render = design and role in ('frontend-engineer', 'qa-engineer', 'design-reviewer')
    if requires_render:
        check('rendered-ui', 'Open the real changed route/screen on a running candidate, not just its source or a mock. Record actual actions, viewport/device, expected and observed visual/interaction results, and artifact link/revision.')
        check('design-conformance', 'Check relevant design identity/component choices, Arabic RTL and mixed text where supported, desktop/mobile breakpoints, accessibility, loading/error and reduced motion as applicable. Record findings and retest.')
    if design and role in ('creative-director','ui-ux-designer','enterprise-ux','design-system-engineer','motion-designer','frontend-engineer','qa-engineer','design-reviewer'):
        check('visual-acceptance', 'Visual acceptance gate: provide before/after evidence of the actual rendered surface (screenshot or rendered observation with viewport), verify selectors/components are used by the target page, check contrast/RTL/responsive/reduced-motion, and after owner deploy verify the deployed artifact before claiming visible success. CSS-only layers without visible structural change do not pass a redesign request.')
    if role in ('design-reviewer','code-reviewer','qa-engineer'):
        check('independent-review', 'Independent reviewer separation: reviewer must not be the implementer of the stage under review; if the same executor performed implementation, state that plainly, do not claim independent review, and record what separate check was done (fresh rendered inspection, tests, diff audit) plus remaining risk.')
    if role == 'design-reviewer':
        check('review-evidence', 'Review the rendered experience against owner outcomes and previous design-source evidence. Identify material defects and retest; distinguish independent review from self-review.')

    return dict(version=VERSION, target=dict(project=row['project'], repo=row['repo'], profile=row['profile'], **target['target']),
        deployment_required=target['deployment_required'], deployment_reason=target['deployment_reason'],
        rendered_artifact_required=requires_render, auto_standards=list(AUTO_STANDARDS), native_surface_allowed=row['flow']=='mobile', checks=checks,
        instruction='Complete every applicable acceptance check with concrete evidence. Do not invent pass results. On missing access, failed checks, unresolved ambiguity or mismatched target, finish blocked with the reason and next clarification. A valid report is provider-attested, not independently verified. Do not merge, deploy or write to other repositories without separate owner authorization. When deployment is required, pre-deploy completion is awaiting deployment verification, never a claim of live success.')


def initial_gate():
    return dict(status='planned', verification='not-observed')


def revision(item, key='revision'):
    value = bounded(item, key, 64)
    require(re.fullmatch(r'(?:[a-fA-F0-9]{40}|[a-fA-F0-9]{64})', value), 'revision must be the full observed Git commit SHA')
    return value.lower()


def same_revision(a, b):
    return a == b


def clean_artifact(raw, expected_revision, target, deployment=False):
    require(isinstance(raw, dict), 'observed running artifact is required')
    env = raw.get('environment')
    require(env in (('staging', 'production') if deployment else ENVIRONMENTS), 'invalid artifact environment')
    require(raw.get('observed') is True, 'artifact must actually have been observed')
    rev = revision(raw)
    require(same_revision(rev, expected_revision), 'artifact revision does not match the candidate')
    clean = dict(environment=env, revision=rev, observed=True, evidence=bounded(raw, 'evidence', 800))
    # Local native applications can use a simulator/device identification in evidence.
    if raw.get('url'):
        clean['url'] = safe_url(raw['url'])
    require(env == 'local' or bool(clean.get('url')), 'a running artifact URL is required outside local execution')
    if target.get('url') and clean.get('url'):
        requested_path=urlsplit(target['url']).path.rstrip('/')
        if requested_path:
            require(urlsplit(clean['url']).path.rstrip('/') == requested_path,
                    'artifact route differs from requested target route')
        if env == target.get('environment') and env in ('staging','production'):
            require(clean['url'] == target['url'], 'artifact URL differs from requested environment surface')
    if deployment:
        require(len(rev) in (40, 64), 'deployment verification requires the full observed revision')
        if target.get('environment'):
            require(env == target['environment'], 'deployment environment differs from requested target')
        if target.get('url'):
            require(clean.get('url') == target['url'], 'deployment URL differs from requested target')
    return clean


def validate_report(brief, raw, state):
    """Return a sanitized report and gate or raise without advancing the task."""
    if state == 'blocked' and raw is None:
        return None, dict(status='blocked', verification='not-observed')
    require(isinstance(raw, dict), 'structured acceptance report required')
    context = raw.get('context_status')
    require(context in ('matched', 'unclear', 'mismatch'), 'invalid context status')
    require(state != 'done' or context == 'matched', 'target is unclear or mismatched; finish blocked and request clarification')
    result = dict(context_status=context)
    if state == 'blocked' and context != 'matched':
        result['clarification'] = bounded(raw, 'clarification', 800)
        if raw.get('repository'):
            result['repository'] = bounded(raw, 'repository', 200)
        if raw.get('surface'):
            result['surface'] = bounded(raw, 'surface', 400)
        return result, dict(status='blocked', verification='provider-reported',
                            reason=result['clarification'])
    repo = bounded(raw, 'repository', 200)
    require(repo.casefold() == brief['target']['repo'].casefold(), 'reported repository differs from the linked target')
    rev = revision(raw)
    surface = bounded(raw, 'surface', 400)
    result.update(repository=repo, revision=rev, surface=surface)
    if brief['target'].get('url'):
        require(raw.get('target_url') and safe_url(raw['target_url']) == brief['target']['url'],
                'reported target URL differs from the requested surface')
        result['target_url'] = brief['target']['url']

    source=brief['target'].get('reuse_source')
    if source and state=='done':
        observed=raw.get('reuse_evidence')
        require(isinstance(observed,dict),'structured reuse evidence required')
        origin=bounded(observed,'repository',200)
        require(origin.casefold()==source['repo'].casefold(),'reported source differs from linked reference')
        source_revision=revision(observed)
        paths=bounded(observed,'source_paths',600)
        receiving=bounded(observed,'receiving_paths',600)
        result['reuse_evidence']=dict(repository=origin,revision=source_revision,source_paths=paths,receiving_paths=receiving)

    rules = {item['id']:item for item in brief['checks']}
    reported = raw.get('checks', [])
    require(isinstance(reported, list) and len(reported) <= len(rules), 'invalid checks list')
    seen = {}
    for item in reported:
        require(isinstance(item, dict), 'invalid check')
        ident = item.get('id')
        status = item.get('status')
        require(isinstance(ident, str) and ident in rules and ident not in seen, 'unknown or duplicate check')
        require(status in ('pass', 'fail', 'not-applicable'), 'invalid check status')
        require(status != 'not-applicable' or rules[ident]['allow_not_applicable'], 'required check cannot be not-applicable: ' + ident)
        seen[ident] = dict(id=ident, status=status, evidence=bounded(item, 'evidence', 700))
    result['checks'] = list(seen.values())
    if state == 'done':
        missing = [ident for ident in rules if ident not in seen or seen[ident]['status'] == 'fail']
        require(not missing, 'missing or failed checks: ' + ', '.join(missing))
    if raw.get('artifact') is not None or (state == 'done' and brief['rendered_artifact_required']):
        result['artifact'] = clean_artifact(raw.get('artifact'), rev, brief['target'])
        if brief['rendered_artifact_required'] and not brief.get('native_surface_allowed'):
            require(result['artifact'].get('url'), 'rendered web acceptance requires the URL actually opened')
    if state == 'blocked':
        return result, dict(status='blocked', verification='provider-reported')
    status = 'passed_pre_deploy' if brief['deployment_required'] or brief['rendered_artifact_required'] else 'passed'
    return result, dict(status=status, verification='provider-reported', candidate_revision=rev)


def learning_details(proposal):
    """Explicit owner-readable reuse decision; private until approved."""
    return {k:bounded(proposal,k,limit) for k,limit in (
        ('owner_summary', 500), ('why', 700), ('where', 500),
        ('acceptance_effect', 700), ('evidence', 700))}


def deployment_gate(row):
    """Mark completed review stage as pending owner-authorized live confirmation."""
    gate = row.get('acceptance_gate', {})
    return dict(gate, status='awaiting_deployment_verification')


ACCEPTANCE_SCHEMA = dict(type='object', required=['context_status'],
    properties=dict(context_status=dict(type='string',enum=['matched','unclear','mismatch']),
        repository=dict(type='string'),revision=dict(type='string'),surface=dict(type='string'),
        target_url=dict(type='string'),clarification=dict(type='string'),
        reuse_evidence=dict(type='object',required=['repository','revision','source_paths','receiving_paths'],properties=dict(repository=dict(type='string'),revision=dict(type='string'),source_paths=dict(type='string'),receiving_paths=dict(type='string'))),
        checks=dict(type='array',items=dict(type='object',required=['id','status','evidence'],
            properties=dict(id=dict(type='string'),status=dict(type='string',enum=['pass','fail','not-applicable']),
                evidence=dict(type='string')))),
        artifact=dict(type='object',required=['environment','revision','observed','evidence'],
            properties=dict(environment=dict(type='string',enum=list(ENVIRONMENTS)),url=dict(type='string'),
                revision=dict(type='string'),observed=dict(type='boolean'),evidence=dict(type='string')))))
