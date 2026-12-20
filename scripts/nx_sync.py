#!/usr/bin/env python3
"""Offline NX Core bootstrap. Preview by default; never commit, push or deploy."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from nx_team import team
from nx_catalog import CatalogError, resolve, slug, list_of_slugs

CORE = Path(__file__).resolve().parents[1]
MANIFEST = ".nx/manifest.json"
START = "<!-- NX-CORE:BEGIN -->"
END = "<!-- NX-CORE:END -->"
BLOCKS = {
    "AGENTS.md": "Read and follow .nx/AGENT_GUIDE.md before working. Use docs/nx/PROJECT_CONTEXT.md for verified project-specific context. Do not bypass local project rules or NX security safeguards.",
    "CLAUDE.md": "@AGENTS.md\n\nUse .claude/skills/ and .claude/agents/ for Claude-specific discovery; .nx/ standards and role guidance remain authoritative.",
}

class Conflict(Exception):
    pass

def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()

def safe_path(root: Path, name: str) -> Path:
    parts = name.split("/")
    if not parts or any(p in ("", ".", "..") or p.lower() == ".git" for p in parts):
        raise Conflict(f"Unsafe path: {name}")
    if Path(name).is_absolute() or "\\" in name:
        raise Conflict(f"Unsafe path: {name}")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise Conflict(f"Symlink refused: {path}")
        if path != root / name and path.exists() and not path.is_dir():
            raise Conflict(f"Parent is not a directory: {path}")
    if path.exists() and not path.is_file():
        raise Conflict(f"Not a regular file: {path}")
    return path

def read(root: Path, name: str) -> bytes | None:
    p = safe_path(root, name)
    return p.read_bytes() if p.exists() else None

def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    except FileNotFoundError as exc:
        raise Conflict("Git is required") from exc

def validate_repo(root: Path, apply: bool) -> None:
    if not root.is_dir():
        raise Conflict(f"Target does not exist: {root}")
    result = git(root, "rev-parse", "--show-toplevel")
    if result.returncode or Path(result.stdout.strip()).resolve() != root:
        raise Conflict("Target must be the root of a Git working tree. For a new project use git init first.")
    head = git(root, "rev-parse", "--verify", "HEAD")
    branch = git(root, "branch", "--show-current").stdout.strip()
    if apply and head.returncode == 0 and (not branch or branch in {"main", "master", "production", "prod", "staging"}):
        raise Conflict("Refusing writes on detached HEAD or common protected branch; create a feature branch first.")

def block(body: str) -> bytes:
    return f"{START}\n{body}\n{END}".encode("utf-8")

def inspect_block(existing: bytes, path: str) -> tuple[int, int] | None:
    a, b = START.encode(), END.encode()
    if a not in existing and b not in existing:
        return None
    if existing.count(a) != 1 or existing.count(b) != 1 or existing.find(a) > existing.find(b):
        raise Conflict(f"Malformed/duplicate NX instruction markers: {path}")
    return existing.find(a), existing.find(b) + len(b)

def load_manifest(root: Path) -> dict:
    raw = read(root, MANIFEST)
    if raw is None:
        return {}
    try:
        m = json.loads(raw)
        if m["schema"] not in (1,2,3):
            raise ValueError("unsupported schema")
        if m["schema"]==3:
            # Entries are {path, sha256} objects, not "path": "hash" pairs:
            # paths containing "api" next to a 64-hex hash trip secret scanners.
            for field in ("files", "blocks"):
                if not isinstance(m[field], list):
                    raise ValueError("unsupported schema")
                m[field] = {e["path"]: e["sha256"] for e in m[field]}
        elif not isinstance(m["files"], dict) or not isinstance(m["blocks"], dict):
            raise ValueError("unsupported schema")
        if m["profile"] not in available_profiles():
            raise ValueError("invalid profile")
        if m["schema"] in (2,3) and (not slug(m.get("project_id")) or not list_of_slugs(m.get("experimental")) or not list_of_slugs(m.get("skills")) or not list_of_slugs(m.get("sectors"))):
            raise ValueError("invalid skill selection")
        for field in ("files", "blocks"):
            for path, sha in m[field].items():
                if not isinstance(path, str) or not isinstance(sha, str) or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
                    raise ValueError("invalid manifest entry")
                safe_path(root, path)
        if set(m["blocks"]) != set(BLOCKS):
            raise ValueError("invalid managed instruction blocks")
        return m
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise Conflict("Invalid NX manifest; restore from Git and review.") from exc

def available_profiles() -> list[str]:
    return sorted(p.stem for p in (CORE / "profiles").glob("*.md"))

def desired_files(profile: str, selection: dict) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    def include(source: Path, dest: str) -> None:
        if source.is_symlink():
            raise Conflict(f"Unexpected symlink in core: {source}")
        files[dest] = source.read_bytes()
    for source in sorted((CORE / "standards").glob("*.md")):
        include(source, ".nx/standards/" + source.name)
    for source in sorted((CORE / "templates").glob("*.md")):
        dest = ".nx/AGENT_GUIDE.md" if source.name == "AGENT_GUIDE.md" else ".nx/templates/" + source.name
        include(source, dest)
    include(CORE / "profiles" / f"{profile}.md", ".nx/PROFILE_REFERENCE.md")
    for record in selection["skills"]:
        folder=CORE/"skills"/record["id"]
        for source in sorted(folder.iterdir()):
            for prefix in (".agents/skills/", ".claude/skills/"):
                include(source, prefix + folder.name + "/" + source.name)
    for source in sorted((CORE/"third_party"/"voltagent").glob("*.md")) + sorted((CORE/"third_party"/"voltagent").glob("*.txt")):
        include(source, ".nx/licenses/voltagent/" + source.name)
    files[".nx/skill-selection.json"]=(json.dumps(selection,indent=2,sort_keys=True)+"\n").encode()
    files[".nx/team.json"] = (json.dumps(team(selection), indent=2) + "\n").encode()
    include(CORE/"registry/workflows.json", ".nx/workflows.json")
    include(CORE/"scripts/docs_check.py", ".nx/docs_check.py")
    for item in sorted((CORE/"documentation-kit").rglob("*")):
        if item.is_symlink():
            raise Conflict("Unexpected documentation symlink")
        if item.is_file():
            include(item, ".nx/" + item.relative_to(CORE).as_posix())
    for source in sorted((CORE / "roles").glob("*.md")):
        for prefix in (".nx/roles/", ".agents/agents/", ".claude/agents/"):
            include(source, prefix + source.name)
    return files

def make_plan(root: Path, requested_profile: str | None, requested_id: str | None = None,
              opt_in=(), opt_out=()) -> tuple[dict[str, bytes], dict, list[str], list[str]]:
    old = load_manifest(root)
    profile = requested_profile or old.get("profile") or "generic"
    if profile not in available_profiles():
        raise Conflict(f"Unknown profile: {profile}")
    if old and profile != old["profile"]:
        raise Conflict(f"Existing profile is {old['profile']}; profile migration requires owner review.")
    project_id=requested_id or old.get("project_id") or profile
    if old and project_id != old.get("project_id",old["profile"]):
        raise Conflict("Project ID migration requires owner review.")
    if not list_of_slugs(list(opt_in)) or not list_of_slugs(list(opt_out)) or set(opt_in)&set(opt_out):
        raise Conflict("Invalid/contradictory experimental opt-in and revocation.")
    previous=set(old.get("experimental",[]))
    if not set(opt_out)<=previous:
        raise Conflict("Cannot revoke an experimental skill that is not enabled.")
    selection=resolve(profile,project_id,sorted((previous|set(opt_in))-set(opt_out)))
    version = (CORE / "VERSION").read_text().strip()
    desired = desired_files(profile,selection)
    writes: dict[str, bytes] = {}
    notices: list[str] = []
    errors: list[str] = []
    removals: list[str] = []
    old_files = old.get("files", {})
    old_blocks = old.get("blocks", {})
    new_files = dict(old_files)
    new_blocks = {}
    for path, sha in old_files.items():
        current = read(root, path)
        if current is None or digest(current) != sha:
            errors.append(f"Managed file changed or missing: {path}")
        if path not in desired:
            parts=path.split("/")
            if (len(parts)==4 and parts[0] in {".agents",".claude"} and parts[1]=="skills"
                    and slug(parts[2]) and parts[3] in {"SKILL.md","LICENSE.txt","UPSTREAM.md"}):
                removals.append(path)
                new_files.pop(path,None)
            else:
                notices.append(f"Retired managed non-skill path retained; review manually: {path}")
    for path, content in desired.items():
        current = read(root, path)
        if path not in old_files and current is not None:
            errors.append(f"Unmanaged file collision: {path}")
        if current != content:
            writes[path] = content
        new_files[path] = digest(content)
    for path, text in BLOCKS.items():
        current = read(root, path)
        existing = current or b""
        try:
            existing.decode("utf-8")
        except UnicodeDecodeError:
            errors.append(f"Instruction file is not UTF-8: {path}")
            continue
        bounds = inspect_block(existing, path)
        desired_block = block(text)
        new_blocks[path] = digest(desired_block)
        if bounds:
            start, stop = bounds
            if path not in old_blocks or digest(existing[start:stop]) != old_blocks[path]:
                errors.append(f"Unmanaged or modified instruction block: {path}")
                continue
            merged = existing[:start] + desired_block + existing[stop:]
        elif path in old_blocks:
            errors.append(f"Missing managed instruction block: {path}")
            continue
        else:
            separator = b"" if not existing else (b"\n" if existing.endswith(b"\n") else b"\n\n")
            merged = existing + separator + desired_block + b"\n"
        if merged != current:
            writes[path] = merged
    # Local project context is a user-maintained document, deliberately not managed by hashes.
    context = "docs/nx/PROJECT_CONTEXT.md"
    if read(root, context) is None:
        if old:
            errors.append(f"Local project context missing: {context}; restore or recreate from reviewed evidence.")
        else:
            writes[context] = (CORE / "profiles" / f"{profile}.md").read_bytes()
    manifest = {"schema": 3, "version": version, "profile": profile, "project_id": project_id,
                "experimental": selection["experimental"], "sectors": selection["sectors"],
                "skills": [x["id"] for x in selection["skills"]],
                "files": [{"path": k, "sha256": v} for k, v in sorted(new_files.items())],
                "blocks": [{"path": k, "sha256": v} for k, v in sorted(new_blocks.items())]}
    raw = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    if read(root, MANIFEST) != raw:
        writes[MANIFEST] = raw
    if errors:
        raise Conflict("Preflight refused; no files written:\n- " + "\n- ".join(errors))
    # Validate all destinations before any mutation, including a missing context/manifest.
    for path in list(writes)+removals:
        safe_path(root, path)
    return writes, manifest, notices, sorted(removals)

def atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nx-tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(content)
        os.chmod(tmp, (path.stat().st_mode & 0o777) if path.exists() else 0o644)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--profile", choices=available_profiles())
    parser.add_argument("--project-id", help="Stable identity for a new generic project")
    parser.add_argument("--enable-experimental", action="append", default=[])
    parser.add_argument("--revoke-experimental", action="append", default=[])
    parser.add_argument("--prune-managed", action="store_true", help="Explicitly allow removal of unchanged, previously managed and now out-of-scope skill text files")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="Write reviewed planned files")
    mode.add_argument("--check", action="store_true", help="Fail if the checkout requires any changes")
    args = parser.parse_args(argv)
    root = args.target.resolve()
    try:
        validate_repo(root, args.apply)
        writes, manifest, notices, removals = make_plan(root, args.profile, args.project_id, args.enable_experimental, args.revoke_experimental)
        print(f"NX Core {manifest['version']} / profile {manifest['profile']} / {root}")
        for n in notices:
            print("NOTICE:", n)
        print(f"{len(writes)} files to write / {len(removals)} managed skill files to remove; {len(manifest['skills'])} selected skills")
        for name in writes:
            print(("UPDATE" if read(root, name) is not None else "CREATE"), name)
        for name in removals:
            print("REMOVE",name)
        if args.check:
            return 1 if writes or removals else 0
        if args.apply:
            if removals and not args.prune_managed:
                raise Conflict("Out-of-scope skill files require explicit --prune-managed; no files written.")
            # Preflight verified original hashes. Delete only formerly managed skill text files.
            for name in removals:
                safe_path(root,name).unlink()
            # Install manifest last so partial I/O failure can be recovered with Git.
            for name, content in writes.items():
                if name != MANIFEST:
                    atomic_write(safe_path(root,name),content)
            if MANIFEST in writes:
                atomic_write(safe_path(root,MANIFEST),writes[MANIFEST])
            verify, _, _, pending_remove = make_plan(root, args.profile)
            if verify or pending_remove:
                raise Conflict("Post-install verification found unexpected drift.")
            print("Installation verified. Review Git changes; nothing committed, pushed or deployed.")
        else:
            print("Preview only; no changes made.")
        return 0
    except (Conflict, CatalogError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
