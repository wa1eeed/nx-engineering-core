"""Bounded read-only worker runtime (NX11, D26).

Runs the deterministic content verifier for one authenticated assignment in
an isolated subprocess: scrubbed environment, temporary working directory,
closed stdin, capped output, CPU/memory/file-size/open-file rlimits, a hard
timeout with process-group kill, and a strict retry policy (denials and
mismatches are never retried; transient failures retry at most once).
The worker reproduces evidence only: it cannot approve, edit, call a
provider or deploy, and its result always requires human review.
"""
import argparse
import json
import os
import resource
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nx_dispatch as dispatch

ROOT = Path(__file__).resolve().parents[1]
MAX_OUTPUT = 65536
AUDIENCE = 'nx-worker'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def _limits(cpu_seconds):
    def apply():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 5))
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024,) * 2)
        resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024,) * 2)
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
        os.setsid()
    return apply


def run_bounded(command, timeout=60, cpu_seconds=30):
    require(isinstance(timeout, (int, float)) and 1 <= timeout <= 300, 'Timeout must be 1-300s')
    require(isinstance(cpu_seconds, int) and 1 <= cpu_seconds <= 120, 'CPU limit must be 1-120s')
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix='nx-worker-') as home:
        env = dict(PATH=os.environ.get('PATH', '/usr/bin:/bin'), HOME=home,
                   PYTHONDONTWRITEBYTECODE='1', PYTHONNOUSERSITE='1', LANG='C.UTF-8')
        proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, cwd=home, env=env,
                                preexec_fn=_limits(cpu_seconds))
        try:
            out, err = proc.communicate(timeout=timeout)
            state = 'completed'
        except subprocess.TimeoutExpired:
            state = 'timeout'
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            out, err = proc.communicate()
        except KeyboardInterrupt:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.communicate()
            raise
    require(len(out) <= MAX_OUTPUT, 'Worker output exceeded cap')
    return dict(state=state, returncode=proc.returncode, stdout=out.decode(errors='replace'),
                stderr=err.decode(errors='replace')[:2000],
                elapsed_ms=int((time.monotonic() - started) * 1000))


def run_assignment(envelope, db, repository, audience=AUDIENCE, timeout=60,
                   max_attempts=2, _command=None, _now=None):
    """Verify the signed envelope (consuming its nonce), then reproduce the
    assigned observation in the bounded subprocess."""
    require(isinstance(max_attempts, int) and 1 <= max_attempts <= 2, 'At most 2 attempts')
    packet = dispatch.verify(envelope, audience, consume=True, now=_now)
    for field in ('project', 'component', 'control', 'sequence'):
        require(field in packet, f'Packet missing {field}')
    command = _command or [sys.executable, '-I', str(ROOT / 'scripts/nx_verify_packet.py'),
                           str(db), packet['project'], packet['component'],
                           packet['control'], str(packet['sequence']), str(repository)]
    attempts = []
    for attempt in range(1, max_attempts + 1):
        result = run_bounded(command, timeout=timeout)
        attempts.append(dict(attempt=attempt, state=result['state'],
                             returncode=result['returncode'], elapsed_ms=result['elapsed_ms']))
        if result['state'] == 'completed' and result['returncode'] in (0, 2):
            break  # success, or a denial/mismatch that must never be retried
    final = attempts[-1]
    output = None
    if final['state'] == 'completed' and result['stdout'].strip():
        try:
            output = json.loads(result['stdout'])
        except ValueError:
            output = None
    if output is not None:
        require(output.get('approval_granted') is False
                and output.get('deployment_authorized') is False
                and output.get('review_required') is True,
                'Worker output violated approval boundary')
    return dict(worker=AUDIENCE, audience=audience, control=packet['control'],
                sequence=packet['sequence'], attempts=attempts, state=final['state'],
                returncode=final['returncode'], result=output,
                review_required=True, approval_granted=False, deployment_authorized=False)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('envelope', type=Path)
    p.add_argument('db', type=Path)
    p.add_argument('repository', type=Path)
    p.add_argument('--audience', default=AUDIENCE)
    p.add_argument('--timeout', type=int, default=60)
    args = p.parse_args()
    os.umask(0o077)
    envelope = json.loads(args.envelope.read_text())
    result = run_assignment(envelope, args.db, args.repository,
                            audience=args.audience, timeout=args.timeout)
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result['state'] == 'completed' and result['returncode'] == 0 else 2


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps(dict(error=str(error))), file=sys.stderr)
        sys.exit(1)
