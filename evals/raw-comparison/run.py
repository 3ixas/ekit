#!/usr/bin/env python3
"""Compare EKit's skills with the raw model. See README.md."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Outside the home folder, because a run's sandbox can't read the home folder.
STAGE = Path("/tmp/ekit-raw-comparison")
PACKAGES = ("typescript@5", "tsx@4", "react@19", "react-dom@19", "@types/react@19", "@types/react-dom@19", "@types/node@22", "jsdom@26", "@types/jsdom@21", "@electric-sql/pglite@0.6.4")
# These need a person or a judge to score them, so they only run when named.
NAMED_ONLY = ("polish-", "replay-", "ios-", "apple-")


def stage(cases: Iterable[str] = ()) -> Path:
    """Copy the plugin, cases and fixtures out, leaving the hidden checks behind."""
    for name in ("plugin", "fixtures", "checks"):
        shutil.rmtree(STAGE / name, ignore_errors=True)
    shutil.copytree(ROOT / "plugins" / "ekit", STAGE / "plugin")
    shutil.copytree(HERE / "cases", STAGE / "plugin" / "evals", ignore=shutil.ignore_patterns(*(f"{prefix}*" for prefix in NAMED_ONLY if not any(case.startswith(prefix) for case in cases))))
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
    if any(case.startswith("polish-") for case in cases):
        stage_browser()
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


def stage_browser() -> None:
    """Put the browser beside the packages, because a run's sandbox can't read the home folder."""
    shell = next(Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell"), None)
    folders = [Path(folder) for folder in os.environ.get("NODE_PATH", "").split(os.pathsep) if folder]
    packages = [next((found.parent for folder in folders for found in folder.rglob(f"{name}/package.json")), None) for name in ("playwright", "playwright-core")]
    if not shell or not all(packages):
        raise SystemExit("polish-* cases need Playwright's Chromium on Linux and NODE_PATH set to its packages, so run them in a model check.")
    for name in ("browser", "browser-packages"):
        shutil.rmtree(STAGE / name, ignore_errors=True)
    shutil.copytree(shell.parent, STAGE / "browser", symlinks=True)
    for package in packages:
        shutil.copytree(package, STAGE / "browser-packages" / package.name, symlinks=True, ignore=shutil.ignore_patterns("node_modules"))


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
    plugin = stage(args.case)
    if args.stage_only:
        return 0
    for case in args.case:
        if (HERE / "cases" / case / "change.json").is_file():
            fetch_change(case)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    command = [
        "claude", "plugin", "eval", str(plugin), "--trust-plugin", "--scaffold", "--keep-temp", "--no-publish",
        "--ablation", "none" if args.no_plain else "with-without", "--threshold", "0", "--runs", str(args.runs), "-j", str(args.jobs),
        "--model", args.model, "--judge-model", args.judge_model,
        "--output-dir", str(args.output_dir.resolve()), "--allow-tools", "Bash", "Edit", "Write", "WebSearch", "WebFetch",
    ]
    for case in args.case:
        command += ["--case", case]
    return subprocess.run(command).returncode


if __name__ == "__main__":
    raise SystemExit(main())
