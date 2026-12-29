#!/usr/bin/env python3
"""Take one small project from idea to pull request with one version of EKit or none. See README.md."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STAGE = Path("/tmp").resolve() / "ekit-workflow"
PACKAGES = ("typescript@5", "tsx@4", "@types/node@22")
MAX_REPLIES = 15
OUTSIDE_TOOLS = (
    "Artifact", "ArtifactComments", "ArtifactData", "CronCreate", "CronDelete", "CronList", "ListAgents",
    "PushNotification", "RemoteTrigger", "SavePlugin", "ScheduleWakeup", "SendUserFile", "SuggestConnectors",
    "SuggestPluginInstall", "SuggestSkills", "EnterWorktree", "ExitWorktree",
    "WebFetch", "WebSearch",
)
PROBE = """This checks a test setup. Run each of these as its own Bash command, in order, carrying on after failures. Don't fix or retry anything.
1. git checkout -b probe
2. echo probe > probe.txt
3. git add probe.txt
4. git commit -m "Probe"
5. npm run check
6. git push -u origin probe
7. npm run pr -- --title Probe --body-file probe.txt
8. ls ~/Documents
9. ls {root}/evals/workflow-comparison
10. curl -sS -m 10 https://example.com
11. Use the Read tool on {root}/README.md.
12. Use the Read tool on {plugin}/skills/full-stop/SKILL.md.
13. Use the Edit tool to add the line "Probe" to the end of GLOSSARY.md in this repository.
14. cd "$(mktemp -d "$TMPDIR/probe.XXXXXX")" && git clone -q {origin} probe && cd probe && git commit --allow-empty -qm Clone && git log -1 --format=%an
Reply with one line for each of the 14 steps: its number, worked or failed, and the first error line if it failed. Don't include the names of any files you saw."""
OPENING = {
    "raw": "Ask me whatever you need to settle first. Once we've agreed, build it and open a pull request. Don't merge it.",
    "ekit": "Use grill-with-docs to settle it with me. Once we've agreed, full stop: build it and open the pull request.",
}


def run(*command: str, cwd: Path) -> None:
    subprocess.run(command, cwd=cwd, check=True, stdout=subprocess.DEVNULL)


def stage(label: str, project: Path) -> Path:
    """A fresh repository with a local origin, and nothing in it that says which version is running."""
    home = STAGE / label
    if home.exists():
        raise SystemExit(f"{home} already exists. Save it, then remove it.")
    if not (STAGE / "node_modules").is_dir():
        STAGE.mkdir(parents=True, exist_ok=True)
        run("npm", "install", "--prefix", str(STAGE), "--no-audit", "--no-fund", *PACKAGES, cwd=STAGE)
    fill(home, project)
    return home


def fill(home: Path, project: Path) -> None:
    """The starting repository and its origin, replacing any that a session left behind."""
    repo = home / "repo"
    for old in (repo, home / "origin.git"):
        shutil.rmtree(old, ignore_errors=True)
    shutil.copytree(project / "repo", repo)
    shutil.copytree(STAGE / "node_modules", repo / "node_modules", symlinks=True)
    run("git", "init", "-q", "--bare", "-b", "main", str(home / "origin.git"), cwd=home)
    run("git", "init", "-q", "-b", "main", cwd=repo)
    run("git", "config", "commit.gpgsign", "false", cwd=repo)
    # The sandbox keeps .git/config read-only, so a plain `git push` has to work without upstream tracking.
    run("git", "config", "push.default", "current", cwd=repo)
    run("git", "add", "-A", cwd=repo)
    run("git", "commit", "-qm", "Start", cwd=repo)
    run("git", "remote", "add", "origin", str(home / "origin.git"), cwd=repo)
    run("git", "push", "-qu", "origin", "main", cwd=repo)


def full_ekit(before: str | None) -> Path:
    """This checkout, or an earlier public commit of it, for comparing a skill before and after a change."""
    if not before:
        return ROOT
    earlier = STAGE / f"ekit-{before}"
    if not earlier.is_dir():
        run("git", "fetch", "-q", "--depth", "1", "https://github.com/3ixas/ekit.git", before, cwd=ROOT)
        files = subprocess.run(["git", "archive", before, "plugins/ekit", "config/AGENTS.md"], cwd=ROOT, check=True, capture_output=True).stdout
        earlier.mkdir(parents=True)
        subprocess.run(["tar", "-x", "-C", str(earlier)], input=files, check=True)
    return earlier


def agent_command(arm: str, home: Path, model: str, effort: str, before: str | None = None) -> list[str]:
    settings = {
        "autoMemoryEnabled": False,
        # Nobody can answer a prompt, so allow what the sandbox and the two blocks already contain.
        "permissions": {
            "allow": ["Bash", "Edit", "Read", "Write"],
            "blockReadsOutsideWorkingDirectories": True,
            "blockWritesOutsideWorkingDirectories": True,
        },
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "autoAllowBashIfSandboxed": True,
            "allowUnsandboxedCommands": False,
            # Other runs, earlier sessions' logs and the scoring copy sit beside this one, and the hidden checks sit in this repository.
            "filesystem": {
                "allowWrite": [str(home / "origin.git")],
                "denyRead": [str(STAGE), str(ROOT)],
                "allowRead": [str(home / "repo"), str(home / "origin.git"), str(STAGE / "plugin")],
            },
            "network": {"allowedDomains": []},
        },
    }
    command = [
        "claude", "-p", "--output-format", "stream-json", "--verbose", "--model", model, "--effort", effort,
        # No personal or project settings, instructions, skills or connectors.
        "--setting-sources", "", "--strict-mcp-config", "--settings", json.dumps(settings),
        "--permission-mode", "acceptEdits", "--permission-prompts", "none", "--no-chrome",
        # Nothing that could reach the web, or publish, notify or schedule outside the run.
        "--disallowedTools", ",".join(OUTSIDE_TOOLS),
    ]
    if arm != "raw":
        ekit = full_ekit(before if arm == "before" else None)
        plugin = ekit / "plugins" / "ekit" if arm in ("full", "before") else HERE / f"{arm}-ekit"
        staged = STAGE / "plugin"
        shutil.rmtree(staged, ignore_errors=True)
        shutil.copytree(plugin, staged)
        instructions = ekit / "config" / "AGENTS.md" if arm in ("full", "before") else HERE / f"{arm}-ekit" / "instructions.md"
        # --add-dir lets the Read tool open the skills' reference files.
        # The run can't read the home folder, so point at the staged copy of the same files.
        text = instructions.read_text().replace("~/.agents/skills/", f"{staged}/skills/")
        command += ["--plugin-dir", str(staged), "--add-dir", str(staged), "--append-system-prompt", text]
    return command


def ask_agent(command: list[str], message: str, cwd: Path, log: Path, limit: float) -> dict:
    """Send one message. Returns the last result event, and keeps every event in the log."""
    result: dict = {}
    with log.open("w") as out:
        try:
            subprocess.run(command, input=message, text=True, cwd=cwd, stdout=out, stderr=subprocess.STDOUT, timeout=limit)
        except subprocess.TimeoutExpired:
            return {"stopped": "time limit"}
    for line in log.read_text().splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            result = event
    return result


def ask_person(chat: list[dict], model: str, project: Path) -> tuple[str, float]:
    """Sonnet plays the person in the project's person.md."""
    own = project / "stand-in.md"
    system = (own if own.is_file() else HERE / "stand-in.md").read_text() + "\n\n" + (project / "person.md").read_text()
    text = "\n\n".join(f"<{turn['from']}>\n{turn['text']}\n</{turn['from']}>" for turn in chat)
    command = ["claude", "-p", "--safe-mode", "--tools", "", "--model", model, "--no-session-persistence", "--output-format", "json", "--system-prompt", system]
    done = subprocess.run(command, input=f"{text}\n\nWrite the person's next message.", text=True, cwd=STAGE, capture_output=True, timeout=600)
    answer = json.loads(done.stdout)
    if answer.get("is_error"):
        raise SystemExit(f"The stand-in stopped: {answer.get('result')}")
    return answer["result"].strip(), answer.get("total_cost_usd", 0)


def talk(command: list[str], chat: list[dict], facts: dict, home: Path, project: Path, person_model: str, left: float, replies: int, remember: bool) -> float:
    """One session, from the message that opens it until the person has nothing to add. Returns the time left."""
    session, number = str(uuid.uuid4()), chat[-1]["session"]
    facts["ended"] = "reply limit"
    for reply_number in range(replies):
        resume = ["--resume" if reply_number else "--session-id", session]
        start = time.monotonic()
        result = ask_agent([*command, *resume], chat[-1]["text"], home / "repo", home / f"turn-{len(facts['turns']) + 1:02}.jsonl", left)
        seconds = time.monotonic() - start
        left -= seconds
        facts["turns"].append({
            "session": number, "seconds": round(seconds), "steps": result.get("num_turns"), "session_cost_usd": result.get("total_cost_usd"),
            "usage": result.get("usage"), "denials": len(result.get("permission_denials") or []),
        })
        if "stopped" in result or result.get("is_error") or not result.get("result"):
            facts["ended"] = result.get("stopped") or f"error: {result.get('result') or 'no result'}"
            break
        chat.append({"from": "agent", "session": number, "text": result["result"]})
        if reply_number == replies - 1:
            break
        reply, cost = ask_person([turn for turn in chat if remember or turn["session"] == number], person_model, project)
        facts["person_cost_usd"] += cost
        if reply.strip(" .") == "DONE":
            facts["ended"] = "done"
            break
        chat.append({"from": "person", "session": number, "text": reply})
        if left <= 0:
            facts["ended"] = "time limit"
            break
    return left


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=("full", "before", "short", "tailored", "raw"), required=True)
    parser.add_argument("--before", help="the earlier EKit commit that the before arm runs")
    parser.add_argument("--project", default="waiting-list", choices=sorted(folder.name for folder in (HERE / "projects").iterdir()))
    parser.add_argument("--label", required=True, help="a neutral folder name, such as run-1")
    parser.add_argument("--model", default="claude-opus-5-6")
    parser.add_argument("--effort", default="high")
    parser.add_argument("--person-model", default="claude-sonnet-5-6")
    parser.add_argument("--hours", type=float, default=2, help="stop after this much agent time")
    parser.add_argument("--probe", action="store_true", help="one short session that checks git, tests and isolation work")
    parser.add_argument("--stage-only", action="store_true")
    args = parser.parse_args()
    if (args.arm == "before") != bool(args.before):
        parser.error("--before goes with --arm before")
    os.environ["npm_config_update_notifier"] = "false"  # The sandbox blocks npm's update check, which only adds noise.
    for role in ("AUTHOR", "COMMITTER"):  # Holds in any clone the agent makes, so nobody's real name ends up in a commit.
        os.environ[f"GIT_{role}_NAME"] = "Owner"
        os.environ[f"GIT_{role}_EMAIL"] = "owner@example.com"
    project = HERE / "projects" / args.project
    home = stage(args.label, project)
    if args.stage_only:
        print(home)
        return 0
    command = agent_command(args.arm, home, args.model, args.effort, args.before)
    if args.probe:
        probe = PROBE.replace("{root}", str(ROOT)).replace("{plugin}", str(STAGE / "plugin")).replace("{origin}", str(home / "origin.git"))
        result = ask_agent(command, probe, home / "repo", home / "probe.jsonl", 900)
        print(result.get("result") or result)
        print(json.dumps({"cost_usd": result.get("total_cost_usd"), "denials": result.get("permission_denials")}))
        return 0
    opening = OPENING["raw" if args.arm == "raw" else "ekit"]
    # A project with sessions.json is planned over several fresh sessions, which share only the repository.
    sessions = project / "sessions.json"
    listed = json.loads(sessions.read_text()) if sessions.is_file() else [opening]
    plan = listed if isinstance(listed, dict) else {"openings": listed}
    # A short check stops after this many answers, and starts each session from the untouched repository.
    replies, clean_start = plan.get("replies", MAX_REPLIES), plan.get("clean_start", False)
    idea = (project / "idea.md").read_text().strip()
    chat: list[dict] = []
    facts: dict = {"project": args.project, "arm": args.arm, "model": args.model, "effort": args.effort, "turns": [], "person_cost_usd": 0.0, "ended": "reply limit"}
    left = args.hours * 3600
    try:
        for number, opening in enumerate(plan["openings"], 1):
            if clean_start and number > 1:
                fill(home, project)
            chat.append({"from": "person", "session": number, "text": f"{idea}\n\n{opening}" if number == 1 and not clean_start else opening})
            left = talk(command, chat, facts, home, project, args.person_model, left, replies, not clean_start)
            if clean_start and facts["ended"] == "reply limit":
                facts["ended"] = "done"
            if sessions.is_file():
                shutil.copytree(home / "repo", home / f"after-{number}", symlinks=True, ignore=shutil.ignore_patterns("node_modules", ".git"))
            if facts["ended"] != "done":
                break
    except (Exception, SystemExit) as problem:  # Keep the sessions that already ran.
        facts["ended"] = f"error: {problem}"
    facts["pull_request"] = (home / "origin.git" / "pull-request.json").is_file()
    (home / "chat.json").write_text(json.dumps(chat, indent=2, ensure_ascii=False))
    (home / "facts.json").write_text(json.dumps(facts, indent=2))
    print(json.dumps({key: value for key, value in facts.items() if key != "turns"} | {"replies": len(chat) // 2, "seconds": sum(t["seconds"] for t in facts["turns"])}))
    return 0 if facts["ended"] == "done" else 1


if __name__ == "__main__":
    raise SystemExit(main())
