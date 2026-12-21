#!/bin/sh
# Run only under a dedicated, logged-in private worker account.
set -eu
cd "$(dirname "$0")/../.."
: "${NX_MCP_ENDPOINT:?Set NX_MCP_ENDPOINT in the private environment file}"
: "${NX_MCP_TOKEN:?Set a dedicated named MCP token in the private environment file}"
: "${NX_EXECUTOR_PROJECTS:?Set an explicit JSON project-to-repository allowlist}"
# Python constructs argv; no eval, shell injection, or secret argument.
exec python3 -c 'import json, os, sys
projects=json.loads(os.environ["NX_EXECUTOR_PROJECTS"])
if not isinstance(projects,dict) or not projects: raise SystemExit("Missing allowlist")
args=["python3","scripts/nx_mcp_runner.py","--endpoint",os.environ["NX_MCP_ENDPOINT"],"--flow","project-intelligence","--adapter-preflight"]
for project in projects: args.extend(["--project",project])
os.execvp(args[0],args+["--","python3","scripts/nx_codex_intake.py"])'
