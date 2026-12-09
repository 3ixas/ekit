#!/usr/bin/env python3
"""Write a dated, read-only Markdown snapshot of every Things 3 goal page.

Run with things.py, which reads the Things database without writing to it:
    uv run --with things.py python things_snapshot.py OUTPUT.md [YYYY-MM-DD]
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path
from typing import Any

HEADINGS = ["This week", "This quarter", "This year", "Later"]
MARK = {"incomplete": "[ ]", "completed": "[x]", "canceled": "[-]"}


def _by_index(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(items, key=lambda item: item.get("index", 0))


def _todos(things: Any, **filters: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    for status in MARK:
        found += things.todos(status=status, **filters)
    return _by_index(found)


def _line(todo: dict[str, Any], today: set[str]) -> str:
    extra = []
    if todo["uuid"] in today:
        extra.append("Today")
    if todo.get("deadline"):
        extra.append(f"deadline {todo['deadline']}")
    suffix = f" ({', '.join(extra)})" if extra else ""
    return f"- {MARK[todo['status']]} {todo['title']}{suffix}"


def _quote(text: str, indent: str = "") -> list[str]:
    return [f"{indent}> {line}" if line else f"{indent}>" for line in text.split("\n")]


def render(things: Any, day: str) -> str:
    today = {todo["uuid"] for todo in things.today()}
    out = ["---", "type: things-snapshot", f"created: {day}", "area: General", "---",
           f"# Things goals snapshot — {day}", "",
           "Read from Things 3 with things.py. `[ ]` open, `[x]` completed, `[-]` cancelled; (Today) marks the week's focus.", ""]
    for area in things.areas():
        out += [f"## {area['title']}", ""]
        projects = [p for status in MARK for p in things.projects(area=area["uuid"], status=status)]
        for project in _by_index(projects):
            state = "" if project["status"] == "incomplete" else f" — {project['status']}"
            someday = " (Someday)" if project.get("start") == "Someday" else ""
            out += [f"### {project['title']}{someday}{state}", ""]
            if project.get("notes"):
                out += _quote(project["notes"]) + [""]
            headings = _by_index(things.tasks(type="heading", project=project["uuid"]))
            for heading in headings:
                items = [_line(t, today) for t in _todos(things, heading=heading["uuid"])]
                out += [f"**{heading['title']}**"] + (items or ["- (none)"]) + [""]
            loose = [t for t in _todos(things, project=project["uuid"]) if not t.get("heading")]
            if loose:
                out += ["**No heading**"] + [_line(t, today) for t in loose] + [""]
            names = [h["title"] for h in headings]
            if names != HEADINGS:
                out += [f"_Headings differ from the standard set: {', '.join(names) or 'none'}_", ""]
        loose = [t for t in _todos(things, area=area["uuid"]) if not t.get("project")]
        if loose:
            out += ["### Loose lines", ""]
            for todo in loose:
                someday = " (Someday)" if todo.get("start") == "Someday" else ""
                out.append(_line(todo, today) + someday)
                if todo.get("notes"):
                    out += _quote(todo["notes"], "  ")
            out.append("")
    stray = list(things.inbox()) + [t for t in things.todos()
                                    if not (t.get("area") or t.get("project") or t.get("heading"))]
    if stray:
        out += ["## Outside the goal areas", ""] + [_line(t, today) for t in stray] + [""]
    return "\n".join(out).rstrip() + "\n"


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    import things  # provided by `uv run --with things.py`

    day = argv[2] if len(argv) == 3 else dt.date.today().isoformat()
    dt.date.fromisoformat(day)
    Path(argv[1]).write_text(render(things, day), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
