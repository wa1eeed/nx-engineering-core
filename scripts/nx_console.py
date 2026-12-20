"""Build the public catalog for the owner console without any runtime records."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def catalog():
    def read(key):
        return json.loads((ROOT/'registry'/(key+'.json')).read_text())
    roles = read('experts')['experts']
    for expert in roles:
        path = (ROOT/expert['instructions']).resolve()
        if path.parent != ROOT/'roles':
            raise ValueError('Unexpected role location')
        expert['guide'] = path.read_text()
    plan = [[v.strip() for v in line.split('|')[1:-1]]
            for line in (ROOT/'docs/RELEASE_QUEUE.md').read_text().splitlines()
            if line.startswith('| NX')]
    return dict(roles=roles, skills=read('skills')['skills'],
                sources=read('design-sources'), plan=plan, flows=read('workflows'))


if __name__ == '__main__':
    print(json.dumps(catalog(), ensure_ascii=False))
