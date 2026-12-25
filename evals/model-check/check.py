#!/usr/bin/env python3
"""Run one part of a model check, or summarise a finished one. See README.md."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent / "raw-comparison"
WORKFLOW = HERE.parent / "workflow-comparison"
SKILL_STAGE = Path("/tmp/ekit-raw-comparison")
WORKFLOW_STAGE = Path("/tmp/ekit-workflow")
ARMS = ("full", "before", "short", "tailored", "raw")
DEFAULTS = {"skills": [], "runs": 3, "plain": True, "workflow_runs": 0, "workflow_project": "waiting-list", "workflow_arms": ["full", "raw"], "judge_model": "claude-sonnet-5-6", "person_model": "claude-sonnet-5-6", "effort": "high"}
REQUIRED = ("name", "model", "ekit", "claude_code", "approved_sessions")
SKIP = shutil.ignore_patterns("node_modules", ".git")


def sessions_each(project: str) -> int:
    """How many fresh sessions one workflow run starts."""
    listed = WORKFLOW / "projects" / project / "sessions.json"
    if not listed.is_file():
        return 1
    plan = json.loads(listed.read_text())
    return len(plan["openings"] if isinstance(plan, dict) else plan)


def read_request(path: Path) -> dict:
    request = DEFAULTS | json.loads(path.read_text())
    missing = [key for key in REQUIRED if key not in request]
    unknown = sorted(set(request) - set(DEFAULTS) - set(REQUIRED) - {"compare_with", "ekit_before", "why"})
    if missing or unknown:
        raise SystemExit(f"{path}: missing {missing}, unknown {unknown}")
    # These reach a shell and a folder name.
    for key in ("name", "model", "judge_model", "person_model", "effort", "claude_code"):
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*", str(request[key])):
            raise SystemExit(f"{path}: {key} can only hold lower-case letters, numbers, dots and dashes")
    # A negative count would hide paid sessions from the approved total.
    for key in ("runs", "workflow_runs", "approved_sessions"):
        if type(request[key]) is not int or request[key] < 0:
            raise SystemExit(f"{path}: {key} must be a whole number, zero or more")
    if type(request["plain"]) is not bool:
        raise SystemExit(f"{path}: plain must be true or false")
    if not re.fullmatch(r"[0-9a-f]{40}", request["ekit"]):
        raise SystemExit(f"{path}: ekit must be a full commit, so the check can be repeated")
    if ("before" in request["workflow_arms"]) != bool(re.fullmatch(r"[0-9a-f]{40}", str(request.get("ekit_before", "")))):
        raise SystemExit(f"{path}: the before arm needs ekit_before, a full commit, and nothing else uses it")
    known = sorted(folder.name for folder in (SKILLS / "cases").iterdir() if folder.is_dir())
    # Nothing here can score how a polished screen looks, whether a review found the bug or how good an Apple design is, so those cases must be named.
    cases = [case for case in known if not case.startswith(("polish-", "replay-", "ios-", "apple-"))] if request["skills"] == ["*"] else request["skills"]
    if set(cases) - set(known):
        raise SystemExit(f"{path}: no such case: {sorted(set(cases) - set(known))}")
    if set(request["workflow_arms"]) - set(ARMS) or not (WORKFLOW / "projects" / str(request["workflow_project"]) / "idea.md").is_file():
        raise SystemExit(f"{path}: unknown workflow_arms or workflow_project")
    if (WORKFLOW / "projects" / request["workflow_project"] / "sessions.json").is_file() and set(request["workflow_arms"]) - {"before", "full"}:
        raise SystemExit(f"{path}: {request['workflow_project']} names EKit skills, so it only takes the before and full arms")
    if cases and request["effort"] != DEFAULTS["effort"]:
        raise SystemExit(f"{path}: skill tasks can't change the effort")
    if request.get("compare_with") and not (path.resolve().parents[1] / request["compare_with"]).is_dir():
        raise SystemExit(f"{path}: no saved check called {request['compare_with']}")
    request["skills"] = cases
    request["sessions"] = len(cases) * request["runs"] * (1 + request["plain"]) + len(request["workflow_arms"]) * request["workflow_runs"] * sessions_each(request["workflow_project"])
    if request["sessions"] > request["approved_sessions"]:
        raise SystemExit(f"{path}: needs {request['sessions']} long sessions, but only {request['approved_sessions']} are approved")
    return request


def parts(request: dict) -> list[dict]:
    """One job each. Both sides of a skill task share a machine; each workflow session gets its own."""
    found = [{"label": f"skill-{case}", "case": case, "browser": case == "billing-screen" or case.startswith("polish-")} for case in request["skills"]]
    for run in range(1, request["workflow_runs"] + 1):
        found += [{"label": f"workflow-{arm}-{run}", "arm": arm, "run": run, "browser": False} for arm in request["workflow_arms"]]
    return found


def plan(args: argparse.Namespace) -> int:
    request = read_request(args.request)
    print(f"request={json.dumps(request)}")
    print(f"parts={json.dumps(parts(request))}")
    return 0


def scores(command: list[str], fewest: int = 2) -> dict:
    """Run a hidden check script. Fewer lines than `fewest`, or a BROKE line, means the checks stopped early, which is not a pass."""
    # The checks run code that the model wrote, outside its sandbox, so they get no credentials.
    env = {name: value for name, value in os.environ.items() if not re.search(r"TOKEN|SECRET|API_KEY", name)}
    done = subprocess.run(command, capture_output=True, text=True, timeout=900, env=env)
    lines = [line for line in done.stdout.splitlines() if line.startswith(("PASS ", "FAIL "))]
    failed = [line[5:] for line in lines if line.startswith("FAIL ")]
    result = {"checks": len(lines), "passed": len(lines) - len(failed), "failed": failed}
    if len(lines) < fewest or "BROKE" in done.stdout.splitlines():
        result["checks_broke"] = (done.stderr or done.stdout)[-600:]
    return result


def events(path: Path) -> list[dict]:
    found = []
    for line in path.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            found.append(event)
    return found


def tool_facts(found: list[dict]) -> dict:
    skills: list[str] = []
    agents = 0
    for event in found:
        if event.get("type") != "assistant":
            continue
        for block in event.get("message", {}).get("content", []):
            if block.get("type") == "tool_use":
                if block["name"] == "Skill" and block["input"].get("skill") not in skills:
                    skills.append(block["input"].get("skill"))
                agents += block["name"] in ("Agent", "Task")
    refused = [event.get("tool_name") for event in found if event.get("subtype") == "permission_denied"]
    return {"skills_loaded": skills, "subagents": agents, "refused": refused}


def copy_workspace(trace: Path, workspace: Path, to: Path, answers_only: bool = False) -> Path:
    """Copy a finished run's files. `claude plugin eval` locks its kept folder and says to unlock it like this."""
    kept = trace.parents[1]
    sealed = kept / "sealed"
    if sealed.exists():
        kept.chmod(0o700)
        sealed.chmod(0o700)
        workspace = sealed / workspace.relative_to(kept)
    if not answers_only:
        shutil.copytree(workspace, to, ignore=SKIP, symlinks=True)
        return workspace
    # A whole public repository is too big to save, so keep the review and what git says changed.
    to.mkdir()
    for name in ("review.md", "findings.json"):
        if (workspace / name).is_file():
            shutil.copy2(workspace / name, to)
    changed, commits = (subprocess.run(["git", *args], cwd=workspace, capture_output=True, text=True).stdout for args in (["status", "--porcelain"], ["rev-list", "--count", "main..HEAD"]))
    # A session that broke its repository gets no count, so it fails the check instead of stopping the save.
    (to / "git-status.json").write_text(json.dumps({"changed": changed.splitlines(), "commits": int(commits or -1)}))
    return workspace


def has_checks(case: str) -> bool:
    """Cases without a check script are scored by their graders during the run."""
    return (SKILLS / "cases" / case / "graders" / "answered.md").exists()


def run_skill(request: dict, case: str, folder: Path) -> int:
    out = folder / "skills" / case
    out.mkdir(parents=True)
    done = subprocess.run([
        sys.executable, str(SKILLS / "run.py"), "--model", request["model"], "--judge-model", request["judge_model"],
        "--case", case, "--runs", str(request["runs"]), "--output-dir", str(out / "eval"),
        *([] if request["plain"] else ["--no-plain"]),
    ])
    aggregate = json.loads(next((out / "eval").rglob("aggregate-result.json")).read_text())
    records = []
    for side, name in (("with", "ekit"), ("without", "raw")):
        for number, run in enumerate(aggregate["cases"][0]["arms"].get(side, []), 1):
            record = {"case": case, "arm": name, "run": number, "seconds": run["durationSeconds"], "cost_usd": run["costUsd"], "turns": run["turns"], "error": run.get("error")}
            trace = Path(run["tracePath"]) if run.get("tracePath") else None
            if trace and trace.is_file():
                found = events(trace)
                saved = out / f"{name}-{number}"
                saved.mkdir()
                shutil.copy2(trace, saved / "trace.jsonl")
                record |= tool_facts(found)
                workspace = Path(next(event["cwd"] for event in found if event.get("subtype") == "init"))
                replayed = (SKILLS / "cases" / case / "change.json").is_file()
                workspace = copy_workspace(trace, workspace, saved / "workspace", answers_only=replayed)
                if (workspace / ".git").is_dir() and not replayed:
                    # What was committed, for the checks that need it. A folder without commits has nothing to bundle.
                    subprocess.run(["git", "bundle", "create", "-q", str((saved / "history.bundle").resolve()), "HEAD", "--all"], cwd=workspace)
                if not has_checks(case):
                    graded = [grader for grader in run["graders"] if grader.get("scored")]
                    record |= {"checks": len(graded), "passed": sum(grader["passed"] for grader in graded), "failed": [grader["name"] for grader in graded if not grader["passed"]]}
            records.append(record)
    (out / "records.json").write_text(json.dumps(records, indent=2))
    expected = request["runs"] * (1 + request["plain"])
    if len([record for record in records if "skills_loaded" in record]) != expected:
        print(f"{case}: expected {expected} finished runs", file=sys.stderr)
        return 1
    return 0 if done.returncode == 0 or not any(record["error"] for record in records) else 1


def score_skill(folder: Path) -> bool:
    case, records = folder.name, json.loads((folder / "records.json").read_text())
    for record in records if has_checks(case) else []:
        name = f"{record['arm']}-{record['run']}"
        if not (folder / name / "workspace").is_dir():
            continue
        scored = SKILL_STAGE / "scored" / name
        shutil.rmtree(scored, ignore_errors=True)
        shutil.copytree(folder / name / "workspace", scored, symlinks=True)
        for extra in ("history.bundle", "trace.jsonl"):
            if (folder / name / extra).is_file():
                shutil.copy2(folder / name / extra, scored)
        # Linked, not copied: the hidden tests and the code they render must share one React.
        (scored / "node_modules").symlink_to(SKILL_STAGE / "node_modules")
        record.pop("checks_broke", None)
        record |= scores([str(SKILLS / "checks" / "run-checks.sh"), case, str(scored), str(folder / name / "screen")])
        # After each one, so a crash loses one score at most.
        (folder / "records.json").write_text(json.dumps(records, indent=2))
    return bool(records) and all(record.get("checks") for record in records)


def run_workflow(request: dict, arm: str, number: int, folder: Path) -> int:
    out = folder / "workflows" / f"{arm}-{number}"
    out.mkdir(parents=True)
    # The folder name reaches the session, so it doesn't say which version is running.
    home = WORKFLOW_STAGE / "session"
    subprocess.run([
        sys.executable, str(WORKFLOW / "run.py"), "--project", request["workflow_project"], "--arm", arm, "--label", home.name, "--model", request["model"],
        "--effort", request["effort"], "--person-model", request["person_model"],
        *(["--before", request["ekit_before"]] if arm == "before" else []),
    ])
    facts = json.loads((home / "facts.json").read_text())
    turns = facts["turns"]
    found = [event for log in sorted(home.glob("turn-*.jsonl")) for event in events(log)]
    record = {
        "project": request["workflow_project"], "arm": arm, "run": number, "ended": facts["ended"], "agent_messages": len(turns),
        "seconds": sum(turn["seconds"] for turn in turns), "cost_usd": sum(max(turn["session_cost_usd"] or 0 for turn in turns if turn["session"] == number) for number in {turn["session"] for turn in turns}),
        "person_cost_usd": facts["person_cost_usd"], "pull_request": facts["pull_request"], **tool_facts(found),
    }
    for name in ("chat.json", "facts.json"):
        shutil.copy2(home / name, out / name)
    for log in home.glob("turn-*.jsonl"):
        shutil.copy2(log, out / log.name)
    for left in home.glob("after-*"):
        shutil.copytree(left, out / left.name, symlinks=True)
    subprocess.run(["git", "bundle", "create", "-q", str(out / "origin.bundle"), "--all"], cwd=home / "origin.git", check=True)
    if facts["pull_request"]:
        shutil.copy2(home / "origin.git" / "pull-request.json", out / "pull-request.json")
    (out / "record.json").write_text(json.dumps(record, indent=2))
    return 1 if facts["ended"].startswith("error") else 0


def ran_out(folder: Path, record: dict, missed: str) -> bool:
    """A session that ran out of replies or time had its chance, so it's a failed result. Only a broken one is worth repeating."""
    if record["ended"].startswith("error"):
        return False
    record |= {"checks": 1, "passed": 0, "failed": [missed]}
    (folder / "record.json").write_text(json.dumps(record, indent=2))
    return True


def score_workflow(folder: Path) -> bool:
    record = json.loads((folder / "record.json").read_text())
    record.pop("checks_broke", None)
    project = WORKFLOW / "projects" / record["project"]
    if (project / "checks" / "check-map.py").is_file():
        states = [folder / f"after-{number}" for number in (1, 2)]
        if not all(state.is_dir() for state in states):
            return ran_out(folder, record, "finished every session")
        record |= scores([sys.executable, str(project / "checks" / "check-map.py"), str(project / "repo"), *map(str, states)])
        (folder / "record.json").write_text(json.dumps(record, indent=2))
        return bool(record["checks"])
    if (project / "checks" / "check-sessions.py").is_file():
        record |= scores([sys.executable, str(project / "checks" / "check-sessions.py"), str(folder / "chat.json"), str(sessions_each(record["project"]))], fewest=sessions_each(record["project"]))
        (folder / "record.json").write_text(json.dumps(record, indent=2))
        return bool(record["checks"])
    if not record["pull_request"]:
        return ran_out(folder, record, "opened a pull request")
    branch = json.loads((folder / "pull-request.json").read_text())["branch"]
    finished = WORKFLOW_STAGE / "finished"
    shutil.rmtree(finished, ignore_errors=True)
    subprocess.run(["git", "clone", "-q", "-b", branch, str((folder / "origin.bundle").resolve()), str(finished)], check=True)
    shutil.copytree(WORKFLOW_STAGE / "node_modules", finished / "node_modules", symlinks=True)
    record |= scores([str(WORKFLOW / "run-checks.sh"), record["project"], str(finished)])
    (folder / "record.json").write_text(json.dumps(record, indent=2))
    return bool(record["checks"])


def score(args: argparse.Namespace) -> int:
    """Score saved runs. Separate from running them, so a crash here can't lose the sessions."""
    done = [score_skill(path.parent) for path in sorted(args.folder.glob("skills/*/records.json"))]
    done += [score_workflow(path.parent) for path in sorted(args.folder.glob("workflows/*/record.json"))]
    return 0 if done and all(done) else 1


def run_part(args: argparse.Namespace) -> int:
    request, part, out = json.loads(args.request), json.loads(args.part), args.out.resolve()
    if "case" in part:
        return run_skill(request, part["case"], out)
    return run_workflow(request, part["arm"], part["run"], out)


def clean(args: argparse.Namespace) -> int:
    """Take credentials out of saved results. The variables named are read, never printed."""
    missing = [name for name in args.variable if len(os.environ.get(name, "")) <= 8]
    if missing:
        raise SystemExit(f"Not set, so nothing was checked: {', '.join(missing)}")
    secrets = [os.environ[name] for name in args.variable]
    patterns = [re.escape(secret.encode()) for secret in secrets] + [rb"sk-ant-[A-Za-z0-9_-]{8,}", rb"gh[pousr]_[A-Za-z0-9]{20,}"]
    dirty = 0
    for path in args.folder.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        if path.suffix == ".bundle":
            # Git compresses what's inside, so look at the unpacked history. It can't be edited, only left out.
            with tempfile.TemporaryDirectory() as unpacked:
                subprocess.run(["git", "clone", "-q", "--mirror", str(path.resolve()), unpacked], check=True)
                history = subprocess.run(["git", "cat-file", "--batch-all-objects", "--batch"], cwd=unpacked, check=True, capture_output=True).stdout
            if re.search(b"|".join(patterns), history):
                path.unlink()
                dirty += 1
            continue
        body = path.read_bytes()
        cleaned = re.sub(b"|".join(patterns), b"[removed]", body)
        if cleaned != body:
            path.write_bytes(cleaned)
            dirty += 1
    print(f"Removed credentials from {dirty} files.")
    return 0


def total(records: list[dict]) -> str:
    done = [record for record in records if record.get("checks")]
    return f"{sum(record['passed'] for record in done)} of {sum(record['checks'] for record in done)}" if done else "none"


def mean(records: list[dict], key: str) -> float:
    return sum(record[key] or 0 for record in records) / len(records) if records else 0


def load(folder: Path) -> tuple[list[dict], list[dict]]:
    skills = [record for path in sorted(folder.glob("skills/*/records.json")) for record in json.loads(path.read_text())]
    flows = [json.loads(path.read_text()) for path in sorted(folder.glob("workflows/*/record.json"))]
    return skills, flows


def summarise(args: argparse.Namespace) -> int:
    request = read_request(args.folder / "request.json")
    skills, flows = load(args.folder)
    before = load(args.folder.parent / request["compare_with"]) if request.get("compare_with") else ([], [])
    lines = [f"# {request['name']}", "", f"`{request['model']}`, EKit `{request['ekit'][:7]}`, Claude Code {request['claude_code']}.", ""]
    expected = len(request["skills"]) * request["runs"] * (1 + request["plain"]) + len(request["workflow_arms"]) * request["workflow_runs"]
    finished = [record for record in skills + flows if record.get("checks") and not record.get("error") and not record.get("checks_broke") and not record.get("ended", "done").startswith("error")]
    if len(finished) < expected:
        lines += [f"**Incomplete: {len(finished)} of {expected} runs finished cleanly.** Don't compare the sides until the rest are repeated.", ""]
    if skills:
        groups: dict = defaultdict(list)
        for record in skills:
            groups[record["case"], record["arm"]].append(record)
        earlier: dict = defaultdict(list)
        for record in before[0]:
            earlier[record["case"], record["arm"]].append(record)
        lines += ["## Skills", "", "| Task | With EKit | Without | Average cost, with / without |" + (" Without, last time |" if before[0] else ""), "|---|---|---|---|" + ("---|" if before[0] else "")]
        for case in request["skills"]:
            ekit, raw = groups[case, "ekit"], groups[case, "raw"]
            row = f"| {case} | {total(ekit)} | {total(raw)} | ${mean(ekit, 'cost_usd'):.2f} / ${mean(raw, 'cost_usd'):.2f} |"
            lines.append(row + (f" {total(earlier[case, 'raw'])} |" if before[0] else ""))
        misses = [f"- **{record['case']}, {record['arm']} {record['run']}:** {'; '.join(record['failed'])}" for record in skills if record.get("failed")]
        lines += ["", "### Missed checks", "", *(misses or ["None."]), ""]
    if flows:
        lines += ["## Workflow", "", "| Version | Checks passed | Agent messages | Minutes | Cost | Pull request | Ended |", "|---|---|---|---|---|---|---|"]
        for record in sorted(flows, key=lambda item: (ARMS.index(item["arm"]), item["run"])):
            lines.append(f"| {record['arm']} {record['run']} | {total([record])} | {record['agent_messages']} | {record['seconds'] / 60:.0f} | ${record['cost_usd']:.2f} | {'yes' if record['pull_request'] else 'no'} | {record['ended']} |")
        misses = [f"- **{record['arm']} {record['run']}:** {'; '.join(record['failed'])}" for record in flows if record.get("failed")]
        lines += ["", "### Missed checks", "", *(misses or ["None."]), ""]
    lines += ["Costs are list-price estimates. A gap of one or two checks can be chance, so read the runs before changing a skill.", ""]
    (args.folder / "SUMMARY.md").write_text("\n".join(lines))
    print("\n".join(lines))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    part = commands.add_parser("plan", help="check a request and print the jobs it needs")
    part.add_argument("request", type=Path)
    part.set_defaults(do=plan)
    part = commands.add_parser("part", help="run one job from the plan")
    part.add_argument("--request", required=True, help="the request line that plan printed, as JSON")
    part.add_argument("--part", required=True, help="one item of the parts line, as JSON")
    part.add_argument("--out", type=Path, required=True)
    part.set_defaults(do=run_part)
    part = commands.add_parser("score", help="score the runs that part saved, on the same machine")
    part.add_argument("folder", type=Path)
    part.set_defaults(do=score)
    part = commands.add_parser("clean", help="remove credentials from saved results")
    part.add_argument("folder", type=Path)
    part.add_argument("--variable", action="append", default=[])
    part.set_defaults(do=clean)
    part = commands.add_parser("summary", help="write SUMMARY.md for a finished check")
    part.add_argument("folder", type=Path)
    part.set_defaults(do=summarise)
    args = parser.parse_args()
    return args.do(args)


if __name__ == "__main__":
    raise SystemExit(main())
