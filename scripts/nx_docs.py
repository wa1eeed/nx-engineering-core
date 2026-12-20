"""Documentation continuity validation (NX24, D34).

Guards the handoff contract: every internal Markdown link resolves, the
decision register is contiguous, the release queue covers NX01-NX25 with
owners and acceptance tests, and the entry points a fresh provider session
needs all exist and cross-reference START_HERE.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY_POINTS = ('AGENTS.md', 'CLAUDE.md', 'README.md', 'docs/START_HERE.md',
                'docs/PROJECT_RECORD.md', 'docs/CONTINUITY.md', 'docs/RELEASE_QUEUE.md',
                'docs/LAUNCH.md', 'docs/MCP.md', 'console/README.md', 'CHANGELOG.md')
LINK = re.compile(r'\]\(([^)\s]+)\)')


def check(root=ROOT):
    problems = []
    for name in ENTRY_POINTS:
        if not (root / name).is_file():
            problems.append(f'missing entry point {name}')
    for name in ('AGENTS.md', 'CLAUDE.md', 'README.md'):
        path = root / name
        if path.is_file() and 'docs/START_HERE.md' not in path.read_text():
            problems.append(f'{name} does not reference docs/START_HERE.md')
    for path in sorted(root.rglob('*.md')):
        if any(part in ('.git', 'node_modules') for part in path.parts):
            continue
        for link in LINK.findall(path.read_text(errors='replace')):
            if link.startswith(('https://', 'http://', 'mailto:', '#', 'nx://')):
                continue
            target = link.split('#')[0]
            if target and not (path.parent / target).exists():
                problems.append(f'broken link {path.relative_to(root)} -> {link}')
    record = (root / 'docs/PROJECT_RECORD.md').read_text()
    decisions = sorted({int(n) for n in re.findall(r'\bD(\d{2})\b', record)})
    if decisions != list(range(1, max(decisions) + 1)):
        problems.append(f'decision register not contiguous: {decisions}')
    queue = (root / 'docs/RELEASE_QUEUE.md').read_text()
    items = re.findall(r'^\| (NX\d{2}) \| ([^|]+) \| (Ready|Partial|Planned) \| ([^|]+) \| ([^|]+) \|',
                       queue, re.M)
    ids = [item[0] for item in items]
    if ids != [f'NX{i:02d}' for i in range(1, 26)]:
        problems.append(f'release queue ids incomplete or out of order: {ids}')
    for ident, _, _, owner, acceptance in items:
        if not owner.strip() or len(acceptance.strip()) < 20:
            problems.append(f'{ident} missing owner or acceptance test')
    changelog = (root / 'CHANGELOG.md').read_text()
    if '## Unreleased' not in changelog:
        problems.append('CHANGELOG missing Unreleased section')
    return dict(ok=not problems, problems=problems, decisions=len(decisions),
                queue_items=len(items))


def main():
    result = check()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
