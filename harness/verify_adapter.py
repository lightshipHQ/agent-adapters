"""Static check for one hosted-platform adapter. Prints no secret values."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path


REQUIRED_METHODS = {"name", "version", "setup", "run"}
REQUIRED_META = {
    "platform",
    "harbor_version",
    "api_version",
    "auth_method",
    "env_vars",
    "mcp_method",
    "callback_method",
    "capabilities",
    "docs_url",
    "status",
}


def _methods(source: str) -> set[str]:
    tree = ast.parse(source)
    for node in tree.body:
        if not isinstance(node, ast.ClassDef) or node.name != "HostedPlatformAgent":
            continue
        found = set()
        for child in node.body:
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.add(child.name)
        return found
    return set()


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: verify_adapter.py adapters/<platform>", file=sys.stderr)
        return 2
    folder = Path(argv[1])
    problems: list[str] = []
    meta_path = folder / "adapter_metadata.json"
    if not meta_path.is_file():
        problems.append("adapter_metadata.json is missing")
        meta = {}
    else:
        meta = json.loads(meta_path.read_text())
        missing = REQUIRED_META - set(meta)
        if missing:
            problems.append("metadata missing " + ", ".join(sorted(missing)))
        if meta.get("auth_method") != "env":
            problems.append("auth_method must be env")
        if meta.get("mcp_method") != "public_tunnel":
            problems.append("mcp_method must be public_tunnel")
        if meta.get("callback_method") not in {"webhook_tunnel", "none"}:
            problems.append("callback_method must be webhook_tunnel or none")
        if not isinstance(meta.get("env_vars"), list) or not meta.get("env_vars"):
            problems.append("env_vars must name the required variables")
    platform = str(meta.get("platform") or folder.name)
    agent = folder / "src" / platform / "agent.py"
    runtime = folder / "src" / platform / "runtime.py"
    if not agent.is_file():
        problems.append("agent.py is missing")
    else:
        methods = _methods(agent.read_text())
        absent = REQUIRED_METHODS - methods
        if absent:
            problems.append("HostedPlatformAgent missing " + ", ".join(sorted(absent)))
    if not runtime.is_file():
        problems.append("runtime.py is missing")
    if problems:
        print("failed")
        for item in problems:
            print(item)
        return 1
    print("passed")
    print(platform)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
