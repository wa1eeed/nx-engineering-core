#!/usr/bin/env python3
"""Versioned, machine-readable NX skill catalog and scope resolution."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys

CORE = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SCOPES = {"global", "sector", "project", "experimental"}
STATUSES = {"active", "experimental", "draft", "retired"}

class CatalogError(ValueError):
    pass

def slug(value):
    return isinstance(value, str) and 0 < len(value) <= 64 and SLUG.fullmatch(value) is not None

def list_of_slugs(value):
    return isinstance(value,list) and all(slug(x) for x in value) and len(set(value))==len(value)

def read_json(p: Path):
    if p.is_symlink():
        raise CatalogError(f"Catalog symlink refused: {p}")
    try:
        data=json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data,dict) or data.get("schema") != 1:
            raise CatalogError(f"Invalid catalog schema: {p}")
        return data
    except (OSError,ValueError) as exc:
        raise CatalogError(f"Cannot load {p}: {exc}") from exc

def load_catalog(core=CORE):
    profiles=read_json(core/"registry/profiles.json").get("profiles")
    if not isinstance(profiles,dict):
        raise CatalogError("Profiles must be an object")
    actual={p.stem for p in (core/"profiles").glob("*.md")}
    if set(profiles)!=actual or any(not slug(k) or not isinstance(v,dict) or not list_of_slugs(v.get("sectors")) for k,v in profiles.items()):
        raise CatalogError("Profiles invalid or out of sync with profile documents")
    allowed_sectors={s for p in profiles.values() for s in p["sectors"]}
    records=read_json(core/"registry/skills.json").get("skills")
    if not isinstance(records,list):
        raise CatalogError("Skills must be a list")
    result={}
    for x in records:
        if not isinstance(x,dict) or set(x)!={"id","version","scope","status","sectors","projects","origin"}:
            raise CatalogError("Skill record has missing or unexpected fields")
        name=x.get("id"); scope=x.get("scope"); status=x.get("status")
        a=x.get("sectors"); b=x.get("projects")
        if not slug(name) or name in result or not isinstance(scope,str) or scope not in SCOPES or not isinstance(status,str) or status not in STATUSES:
            raise CatalogError(f"Invalid/duplicate ID, scope or status: {name}")
        if not list_of_slugs(a) or not list_of_slugs(b) or not set(a)<=allowed_sectors:
            raise CatalogError(f"Invalid sector or project selectors: {name}")
        if (scope=="global" and (a or b)) or (scope=="sector" and (not a or b)) or (scope=="project" and (not b or a)) or (scope=="experimental" and (a or b)):
            raise CatalogError(f"Selectors do not match scope: {name}")
        if (status=="experimental")!=(scope=="experimental") and status not in {"draft","retired"}:
            raise CatalogError(f"Experimental scope/status mismatch: {name}")
        if not isinstance(x.get("version"),str) or not SEMVER.fullmatch(x["version"]):
            raise CatalogError(f"Invalid skill version: {name}")
        if not isinstance(x.get("origin"),str) or x["origin"] not in {"nx","adapted"}:
            raise CatalogError(f"Invalid origin: {name}")
        folder=core/"skills"/name
        source=folder/"SKILL.md"
        if folder.is_symlink() or source.is_symlink() or not source.is_file():
            raise CatalogError(f"Missing/unsafe skill manifest: {name}")
        raw=source.read_text(encoding="utf-8")
        fields=raw.splitlines()
        if not fields or fields[0]!="---":
            raise CatalogError(f"Missing front matter: {name}")
        try: end=fields.index("---",1)
        except ValueError as exc: raise CatalogError(f"Malformed front matter: {name}") from exc
        if f"name: {name}" not in fields[1:end] or not any(f.startswith("description: ") and f[13:].strip() for f in fields[1:end]):
            raise CatalogError(f"Skill metadata/name mismatch: {name}")
        for file in folder.iterdir():
            if file.is_symlink() or not file.is_file() or file.name not in {"SKILL.md","LICENSE.txt","UPSTREAM.md"}:
                raise CatalogError(f"Unreviewed skill asset (v0.2 accepts text only): {file}")
        if x["origin"]=="adapted" and not all((folder/f).is_file() for f in ("LICENSE.txt","UPSTREAM.md")):
            raise CatalogError(f"Missing upstream license or provenance: {name}")
        desc=next(f[len("description: "):] for f in fields[1:end] if f.startswith("description: "))
        result[name]={**x,"description":desc,"entrypoint":f"skills/{name}/SKILL.md",
                      "provenance":f"skills/{name}/UPSTREAM.md" if x["origin"]=="adapted" else None}
    actual_skills={p.name for p in (core/"skills").iterdir() if p.is_dir()}
    if set(result)!=actual_skills:
        raise CatalogError("Catalog and skill directories differ")
    return profiles,result

def resolve(profile, project_id=None, experimental=(), core=CORE):
    profiles,records=load_catalog(core)
    if profile not in profiles or not slug(project_id or profile):
        raise CatalogError("Invalid profile/project ID")
    project_id=project_id or profile
    # Binding a named product profile to a different ID would allow unintended project scope.
    if profile!="generic" and project_id!=profile:
        raise CatalogError("Named profiles use their own project ID; use generic for new projects")
    if profile=="generic" and project_id in profiles and project_id!="generic":
        raise CatalogError("Reserved product ID requires its named profile")
    if not list_of_slugs(list(experimental)):
        raise CatalogError("Invalid experimental opt-ins")
    requested=set(experimental)
    for id in requested:
        if id not in records or records[id]["scope"]!="experimental" or records[id]["status"]!="experimental":
            raise CatalogError(f"Not an available experimental skill: {id}")
    sectors=set(profiles[profile]["sectors"])
    selected=[]
    for id,x in sorted(records.items()):
        if x["status"] not in {"active","experimental"}: continue
        if (x["scope"]=="global" or
            (x["scope"]=="sector" and sectors.intersection(x["sectors"])) or
            (x["scope"]=="project" and project_id in x["projects"]) or
            (x["scope"]=="experimental" and id in requested)):
            selected.append(x)
    return {"schema":1,"profile":profile,"project_id":project_id,"sectors":sorted(sectors),
            "experimental":sorted(requested),"skills":selected}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile")
    p.add_argument("--project-id")
    p.add_argument("--experimental",action="append",default=[])
    a=p.parse_args()
    try:
        if a.profile:
            result=resolve(a.profile,a.project_id,a.experimental)
        else:
            if a.project_id or a.experimental: raise CatalogError("Specify --profile")
            profiles,records=load_catalog()
            result={"schema":1,"profiles":profiles,"skills":list(records.values())}
        print(json.dumps(result,indent=2,sort_keys=True))
        return 0
    except (CatalogError,OSError) as e:
        print(f"ERROR: {e}",file=sys.stderr)
        return 2

if __name__=="__main__": raise SystemExit(main())
