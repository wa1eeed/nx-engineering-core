"""Synthetic end-to-end review exercise. No project credentials or retained queue."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def rehearse():
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        def run(*cmd, expected=0):
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            if r.returncode != expected:
                raise RuntimeError(r.stderr or r.stdout)
            return r.stdout

        def git(*args):
            return run('git','-C',d,*args).strip()

        def queue(*args, expected=0):
            return json.loads(run(sys.executable,'scripts/nx_queue.py',str(folder/'queue.sqlite'),
                                  'demo','api',*args,expected=expected))

        def commit(text):
            (folder/'README.md').write_text(text)
            git('add','README.md')
            git('-c','user.name=Fixture','-c','user.email=test@example.invalid',
                '-c','commit.gpgSign=false','commit','-m','fixture')
            (folder/'report.json').write_text(run(sys.executable,'scripts/nx_assess.py',d))
            return git('rev-parse','HEAD')

        git('init')
        rev = commit('# Rollback\nDeploy version A')
        path = str(folder/'report.json')
        first = queue('import',rev,path)
        repeat = queue('import',rev,path)
        name = 'application-rollback'
        row = next(r for r in queue('list') if r['control']==name)
        assigned = queue('assign',name,str(row['seq']),'reviewer','case-1','2030-01-01')
        packet = queue('packet',name,str(assigned['seq']))
        if packet['permissions'] or packet['mode'] != 'read-only' or packet['revision'] != rev:
            raise RuntimeError('Unexpected packet scope')
        result = json.loads(run(sys.executable, 'scripts/nx_verify_packet.py',
                                str(folder/'queue.sqlite'), 'demo', 'api', name,
                                str(assigned['seq']), d))
        if not result['reproduced'] or result['approval_granted']:
            raise RuntimeError('Unexpected verification result')
        form = queue('form',name,str(assigned['seq']))
        form.update(disposition="supported", evidence_ids=["fixture-1"], recommendation="Review drill",
                    retest="Reproduce with synthetic data")
        returned = folder/'response.json'
        returned.write_text(json.dumps(form))
        receipt = queue('submit',name,str(assigned['seq']),str(returned))
        if not receipt['review_required']:
            raise RuntimeError('Review bypassed')
        queue('accept',name,str(receipt['sequence']),'reviewer','drill-1')
        rev = commit('# New runbook awaiting review')
        queue('import',rev,path)
        gate = queue('gate',rev,expected=2)
        events = queue('export')
        (folder/'events.json').write_text(json.dumps(events))
        run('node','-e',"""const normalize=require('./design/events.js')
const rows=normalize(JSON.parse(require('fs').readFileSync(process.argv[1])))
const task=rows.filter(r=>r.task==='api/application-rollback')
if(task[0].state!=='open'||!task.some(r=>r.state==='accepted')) process.exit(1)
""",str(folder/'events.json'))
        if first['changes'] != 9 or repeat['changes'] or name not in gate['review_blockers']:
            raise RuntimeError('Unexpected review lifecycle')
        return dict(verification=result["reproduced"], first=first, repeat=repeat, reopened=name, events=len(events), gate=gate)


if __name__ == '__main__':
    print(json.dumps(rehearse(), indent=2))
