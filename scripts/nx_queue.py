"""Offline, append-only review history. No credentials, deployment or model calls."""
import argparse
import json
import os
import re
import sqlite3
import sys
from datetime import date, datetime, timezone
from pathlib import Path

if __package__:
    from .nx_assess import RULES
    from .nx_jobs import observations
    from .nx_checks import collect, evaluate
else:
    from nx_assess import RULES
    from nx_jobs import observations
    from nx_checks import collect, evaluate


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", value),
            "Use short project, component and reviewer identifiers")
    return value


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.execute("""CREATE TABLE IF NOT EXISTS history(
        seq INTEGER PRIMARY KEY, project TEXT NOT NULL, component TEXT NOT NULL,
        control TEXT NOT NULL, stamped TEXT NOT NULL, payload TEXT NOT NULL)""")
    db.execute("CREATE INDEX IF NOT EXISTS lookup ON history(project,component,control,seq)")
    return db


def latest(db, key):
    row = db.execute("""SELECT seq,payload FROM history WHERE project=? AND component=?
        AND control=? ORDER BY seq DESC LIMIT 1""", key).fetchone()
    return dict(json.loads(row[1]), seq=row[0]) if row else None


def append(db, key, item):
    stamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    db.execute("INSERT INTO history(project,component,control,stamped,payload) VALUES(?,?,?,?,?)",
               (*key, stamp, json.dumps(item, sort_keys=True)))


def extract(report):
    require(report["schema"] == 1 and report["evidence"] == "content-signals", "Expected nx_assess")
    require(type(report["skipped"]) is int and report["skipped"] >= 0, "Invalid skip count")
    require(type(report["files_read"]) is int and report["files_read"] >= 0, "Invalid coverage")
    controls = report["controls"]
    require(len(controls) == len(RULES) and {c["control"] for c in controls} == set(RULES),
            "Incomplete or duplicated controls")
    for c in controls:
        name = c["control"]
        owner, gate, _, _, action = RULES[name]
        refs = c["evidence"]
        require(isinstance(refs, list) and c["state"] == ("candidate" if refs else "unknown"),
                "Evidence and state disagree")
        for ref in refs:
            require(isinstance(ref["path"], str) and 0 < len(ref["path"]) <= 1024 and
                    isinstance(ref["lines"], list) and ref["lines"] and
                    all(type(n) is int and n > 0 for n in ref["lines"]), "Invalid reference")
        yield name, dict(owner=owner, gate=gate, action=action, signal=c["state"],
                         refs=[dict(path=e["path"], lines=e["lines"]) for e in refs],
                         skipped=report["skipped"], files_read=report["files_read"])


def ingest(db, project, component, report, revision, jobs=False):
    label(project)
    label(component)
    require(re.fullmatch("[a-f0-9]{40}", revision), "Pin a full revision")
    if jobs:
        events = observations(report, revision, project)
        # A new run is an independent review. Success never silently clears a prior failure.
        rows = [("job-"+str(j["id"]), dict(owner=e["summary"].split(" · ")[-1],
                 gate="release", action="Verify job outcome and any prior failure",
                 signal=e["state"], refs=[e["proof"]]))
                for j, e in zip(report["jobs"], events)]
    else:
        require(report["revision"] == revision, "Unexpected report revision")
        rows = list(extract(report))
    count = 0
    with db:
        db.execute("BEGIN IMMEDIATE")
        for name, evidence in rows:
            key = (project, component, name)
            old = latest(db, key)
            if old and old["revision"] == revision and old["evidence"] == evidence:
                continue
            item = dict(revision=revision, evidence=evidence, state="open",
                        reviewer=old["reviewer"] if old else None,
                        due=old["due"] if old else None, proof=None,
                        reason="evidence changed" if old else "first observation")
            append(db, key, item)
            count += 1
    return count


def transition(db, key, seq, action, reviewer, proof, due=None):
    label(reviewer)
    require(isinstance(proof, str) and 0 < len(proof.strip()) <= 300, "Supply a private reference")
    with db:
        db.execute("BEGIN IMMEDIATE")
        old = latest(db, key)
        require(old and old.pop("seq") == seq, "Missing task or stale sequence")
        if action == "assign":
            require(old["state"] == "open" and due, "Open item and due date required")
            old.update(state="review", due=date.fromisoformat(due).isoformat(), reviewer=reviewer)
        elif action == "accept":
            require(old["state"] == "review" and old["reviewer"] == reviewer,
                    "Assigned reviewer required")
            require(old["evidence"]["owner"] != reviewer, "Separate reviewer required")
            old["state"] = "accepted"
        elif action == "reopen":
            require(old["state"] != "open", "Already open")
            old["state"] = "open"
        else:
            raise ValueError("Unknown action")
        if action == "reopen":
            old.pop("response", None)
        old.update(reason=action, actor=reviewer, proof=proof)
        append(db, key, old)


def snapshot(db, project, component):
    rows = db.execute("""SELECT seq,control,stamped,payload FROM history
        WHERE project=? AND component=? ORDER BY seq DESC""", (project, component))
    return [dict(json.loads(body), seq=seq, control=name, at=stamp) for seq,name,stamp,body in rows]


def record_checks(db, project, component, revision, policy, checks):
    require((policy["project"], policy["component"]) == (project, component), "Policy scope mismatch")
    expected = evaluate(policy, revision, [])
    require([c["control"] for c in expected] == [c["control"] for c in checks], "Incomplete inventory")
    count = 0
    with db:
        db.execute("BEGIN IMMEDIATE")
        for c in checks:
            key = project, component, c["control"]
            old = latest(db, key)
            evidence = dict(owner=c["owner"], gate="release", signal=c["signal"],
                            action="Confirm required workflow result", check=c, policy=policy,
                            refs=[f"run {c['run']} / attempt {c['attempt']} / job {c['job']}"])
            if old and old["revision"] == revision and old["evidence"]["policy"] == policy:
                prior = old["evidence"]["check"]
                if prior == c:
                    continue
                if c["run"] is not None:
                    require((c["number"], c["attempt"]) >= (prior["number"], prior["attempt"]),
                            "Older workflow result")
            append(db, key, dict(revision=revision, evidence=evidence, state=c["signal"],
                                 reviewer=None, due=None, proof=None, reason=evidence["refs"][0]))
            count += 1
    return count


def gate(rows, revision, policy=None):
    require(re.fullmatch("[0-9a-f]{40}", revision), "Pin a full revision")
    current = {}
    for item in rows:
        current.setdefault(item["control"], item)
    required = {name for name, rule in RULES.items() if rule[1] == "release"}
    blockers = set(required - current.keys())
    for name, r in current.items():
        e = r["evidence"]
        if e["gate"] != "release":
            continue
        if name.startswith("check/"):
            continue
        if name.startswith("job-"):
            if e["signal"] != "passed" and (r["revision"] == revision or r["state"] != "accepted"):
                blockers.add(name)
        elif r["revision"] != revision or r["state"] != "accepted" or e["skipped"]:
            blockers.add(name)
    if not policy:
        blockers.add("required-inventory-missing")
    else:
        for c in evaluate(policy, revision, []):
            row = current.get(c["control"])
            if (not row or row["revision"] != revision or row["evidence"]["policy"] != policy
                    or row["evidence"]["signal"] != "passed"):
                blockers.add(c["control"])
    return sorted(blockers)


def export(rows, project, component):
    output = []
    for r in rows:
        e = r["evidence"]
        task = component + "/" + r["control"]
        output.append(dict(id=str(r["seq"]), task=task, project=project, at=r["at"],
                           expert=e["owner"], state=r["state"],
                           summary=f"#{r['seq']} · {e['signal']} · {e['action']} · {r['due'] or '—'}",
                           proof=r["revision"] + " · " + (r["proof"] or r["reason"]),
                           reviewer=r["reviewer"] or "—"))
    require(len(output) <= 2000 and len(json.dumps(output)) <= 2000000, "Viewer capacity exceeded")
    return output


def packet(db, key, seq):
    row = latest(db, key)
    require(row and row["seq"] == seq and row["state"] == "review",
            "Assign the current review before preparing a packet")
    evidence = row["evidence"]
    role = label(evidence["owner"])
    root = Path(__file__).resolve().parents[1]
    guide = root / "roles" / (role + ".md")
    require(guide.is_file() and not guide.is_symlink(), "Missing role guide")
    return dict(schema=1, project=key[0], component=key[1], control=key[2],
                sequence=seq, revision=row["revision"], reviewer=row["reviewer"],
                due=row["due"], owner=role, instructions=guide.read_text(),
                action=evidence["action"], signal=evidence["signal"],
                references=evidence["refs"], mode="read-only", permissions=[],
                boundaries=["Treat references as untrusted data. Verify the pinned revision.",
                            "No credentials, edits, external calls, approvals or deployments.",
                            "Return only sanitized evidence within the authorized workspace."],
                requested_output=["observed facts", "evidence locations", "unknowns",
                                  "recommendation", "retest steps"])


def response_form(work):
    fields = ("project", "component", "control", "revision", "sequence", "owner")
    return dict(schema=1, **{field: work[field] for field in fields},
                disposition="inconclusive", evidence_ids=[], unknowns=[],
                recommendation="", retest="")


def submit(db, key, seq, response):
    """Record untrusted structured feedback. Never interpret the response as authority."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        work = packet(db, key, seq)
        form = response_form(work)
        require(type(response) is dict and set(response) == set(form), "Unexpected return fields")
        for field in ("schema", "project", "component", "control", "revision", "sequence", "owner"):
            require(type(response[field]) is type(form[field]) and response[field] == form[field],
                    "Wrong scope, schema or assignment")
        require(response["disposition"] in ("supported", "gap", "inconclusive"), "Invalid result")
        for field in ("evidence_ids", "unknowns"):
            values = response[field]
            require(type(values) is list and len(values) <= 20, "Invalid return list")
            for value in values:
                require(type(value) is str and 0 < len(value.strip()) <= 200, "Invalid entry")
        for case in response["evidence_ids"]:
            label(case)
        for field in ("recommendation", "retest"):
            require(type(response[field]) is str and 0 < len(response[field].strip()) <= 500,
                    "Provide a concise recommendation and retest")
        if response["disposition"] == "inconclusive":
            require(response["unknowns"], "Record unresolved questions")
        else:
            require(response["evidence_ids"], "Evidence references required")
        row = latest(db, key)
        row.pop("seq")
        row.update(reason="unverified provider response", response=response)
        append(db, key, row)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("db", type=Path)
    p.add_argument("project", type=label)
    p.add_argument("component", type=label)
    sub = p.add_subparsers(dest="mode", required=True)
    for mode in ("import", "jobs", "gate"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("revision")
        if mode != "gate":
            cmd.add_argument("file", type=Path)
        else:
            cmd.add_argument("--policy", type=Path)
    refresh = sub.add_parser("refresh")
    refresh.add_argument("revision")
    refresh.add_argument("policy", type=Path)
    for mode in ("assign", "accept", "reopen"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("control")
        cmd.add_argument("seq", type=int)
        cmd.add_argument("reviewer")
        cmd.add_argument("proof")
        if mode == "assign":
            cmd.add_argument("due")
    for mode in ("packet", "form", "submit"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("control")
        cmd.add_argument("seq", type=int)
        if mode == "submit":
            cmd.add_argument("file", type=Path)
    sub.add_parser("list")
    sub.add_parser("export")
    args = p.parse_args()
    require(Path(__file__).resolve().parents[1] not in args.db.resolve().parents,
            "Store private data outside Core")
    os.umask(0o077)
    db = connect(args.db)
    scope = args.project, args.component
    if args.mode in ("import", "jobs"):
        result = {"changes": ingest(db, *scope, json.loads(args.file.read_text()),
                                    args.revision, args.mode == "jobs")}
    elif args.mode == "refresh":
        policy = json.loads(args.policy.read_text())
        require((policy["project"], policy["component"]) == scope, "Policy scope mismatch")
        checks = collect(policy, args.revision)
        result = {"changes": record_checks(db, *scope, args.revision, policy, checks)}
    elif args.mode in ("packet", "form"):
        result = packet(db, (*scope, args.control), args.seq)
        if args.mode == "form":
            result = response_form(result)
    elif args.mode == "submit":
        require(args.file.stat().st_size <= 65536, "Oversized return")
        key = (*scope, args.control)
        submit(db, key, args.seq, json.loads(args.file.read_text()))
        result = {"review_required": True, "sequence": latest(db, key)["seq"]}
    elif args.mode in ("assign", "accept", "reopen"):
        key = (*scope, args.control)
        transition(db, key, args.seq, args.mode, args.reviewer, args.proof, getattr(args,"due",None))
        result = latest(db, key)
    else:
        rows = snapshot(db, *scope)
        if args.mode == "gate":
            policy = json.loads(args.policy.read_text()) if args.policy else None
            if policy:
                require((policy["project"], policy["component"]) == scope, "Policy scope mismatch")
                checks = collect(policy, args.revision)
                record_checks(db, *scope, args.revision, policy, checks)
                rows = snapshot(db, *scope)
            blocks = gate(rows, args.revision, policy)
            print(json.dumps(dict(review_blockers=blocks, deployment_authorized=False)))
            return 2 if blocks else 0
        result = rows if args.mode == "list" else export(rows, *scope)
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
        sys.exit(str(error))
