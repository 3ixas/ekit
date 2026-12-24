#!/usr/bin/env python3
"""Compare EKit's skills with the raw model. See README.md."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Outside the home folder, because a run's sandbox can't read the home folder.
STAGE = Path("/tmp/ekit-raw-comparison")
PACKAGES = ("typescript@5", "tsx@4", "react@19", "react-dom@19", "@types/react@19", "@types/react-dom@19", "@types/node@22", "jsdom@26", "@types/jsdom@21", "@electric-sql/pglite@0.6.4")


def stage() -> Path:
    """Copy the plugin, cases and fixtures out, leaving the hidden checks behind."""
    for name in ("plugin", "fixtures", "checks"):
        shutil.rmtree(STAGE / name, ignore_errors=True)
    shutil.copytree(ROOT / "plugins" / "ekit", STAGE / "plugin")
    shutil.copytree(HERE / "cases", STAGE / "plugin" / "evals")
    shutil.copytree(HERE / "fixtures", STAGE / "fixtures")
    explainer = STAGE / "fixtures" / "sync-explainer"
    for name in ("scripts/skills.py", "tests/test_skills.py", "docs/agent-portability.md"):
        (explainer / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, explainer / name)
    node = subprocess.run(["node", "--version"], check=True, capture_output=True, text=True).stdout.strip()
    if int(node.lstrip("v").split(".")[0]) < 22:
        raise SystemExit(f"Needs Node 22 or later, because confirm-dialog's own tests fail on older versions. Found {node}.")
    if not (STAGE / "node_modules").is_dir():
        subprocess.run(["npm", "install", "--prefix", str(STAGE), "--no-audit", "--no-fund", *PACKAGES], check=True)
    return STAGE / "plugin"


def fetch_change(case: str) -> None:
    """Rebuild a public repository's merged change as two commits, `main` and `change`, with no later history."""
    change = json.loads((HERE / "cases" / case / "change.json").read_text())
    repo = STAGE / "changes" / case
    shutil.rmtree(repo, ignore_errors=True)
    who = {f"GIT_{role}_{part}": value for role in ("AUTHOR", "COMMITTER") for part, value in (("NAME", "fixture"), ("EMAIL", "fixture@example.com"))}

    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], check=True, stdout=subprocess.PIPE, text=True, env=os.environ | who).stdout.strip()

    repo.mkdir(parents=True)
    git("init", "-q", "--bare")
    git("fetch", "-q", "--depth", "1", change["repository"], change["base"], change["head"])
    start = git("commit-tree", f"{change['base']}^{{tree}}", "-m", "Start")
    git("update-ref", "refs/heads/main", start)
    git("update-ref", "refs/heads/change", git("commit-tree", f"{change['head']}^{{tree}}", "-p", start, "-m", change["title"]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--judge-model", default="claude-sonnet-5-6")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--no-plain", action="store_true", help="skip the runs without EKit")
    parser.add_argument("--stage-only", action="store_true")
    args = parser.parse_args()
    plugin = stage()
    if args.stage_only:
        return 0
    changes = [path.parent.name for path in sorted((HERE / "cases").glob("*/change.json"))]
    for case in changes:
        if not args.case or case in args.case:
            fetch_change(case)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    command = [
        "claude", "plugin", "eval", str(plugin), "--trust-plugin", "--scaffold", "--keep-temp", "--no-publish",
        "--ablation", "none" if args.no_plain else "with-without", "--threshold", "0", "--runs", str(args.runs), "-j", str(args.jobs),
        "--model", args.model, "--judge-model", args.judge_model,
        "--output-dir", str(args.output_dir.resolve()), "--allow-tools", "Bash", "Edit", "Write",
    ]
    for case in args.case:
        command += ["--case", case]
    return subprocess.run(command).returncode


if __name__ == "__main__":
    raise SystemExit(main())
