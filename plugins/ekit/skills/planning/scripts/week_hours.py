#!/usr/bin/env python3
"""Offline arithmetic for the planning skill: planned hours and completed hours on FlowSavvy.

Reads JSON the agent saved from the connected FlowSavvy tools, and the planning model from the vault's
registry note. It never calls a service, writes a file or holds a personal rule.

  week  --registry NOTE --start MONDAY --open FILE [FILE...] --completed FILE [FILE...]
        --schedule FILE [--changes FILE] [--weekly-hours N] [--today DAY]
        Counted hours FlowSavvy has placed in the week, plus proposed changes, against the weekly hours.
        Also lists what the review has to settle.
  done  --registry NOTE --start MONDAY --open FILE [FILE...] --completed FILE [FILE...]
        --schedule FILE [--weekly-hours N]
        Hours of tasks ticked that week, counting each at its estimate.

--open and --completed are every saved page of list_items for tasks, with completed false and true.
--schedule is get_schedule for that week. For done it also covers the seven days before and the day after, so
work ticked across a Sunday night is counted in one week only.

--changes adds up a proposal before anything is written:
  {"choose": {"<Inbox task id>": "<list name>"}, "estimates": {"<task id>": 45}, "return": ["<task id>"],
   "skip": {"<repeat id>": ["<occurrence date>"]}, "new": [{"title": "...", "list": "Chores", "minutes": 30}]}

--weekly-hours is the figure in force when a weekly note has changed it from the registry's.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

MODEL_KEYS = ("timezone", "lists", "inbox_horizons", "budget", "uncounted_titles", "ageing_weeks", "at_risk_days")
BUDGET_KEYS = ("weekly_hours", "capped_list", "capped_hours")
HORIZONS = ("asap", "high", "normal", "low")


class PlanningError(Exception):
    """A problem the agent must report rather than work around."""


def load_model(note: Path) -> dict[str, Any]:
    """The first ```json block under the registry note's "Machine-readable model" heading."""
    try:
        text = note.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise PlanningError(f"registry note not found at {note}") from None
    match = re.search(r"^#+ Machine-readable model\s*$(.*?)^```json\s*$(.*?)^```\s*$", text, re.M | re.S)
    if not match:
        raise PlanningError('no ```json block under a "Machine-readable model" heading')
    try:
        model = json.loads(match.group(2))
    except json.JSONDecodeError as exc:
        raise PlanningError(f"registry model is not valid JSON: {exc}") from None
    missing = [k for k in MODEL_KEYS if k not in model]
    missing += [f"budget.{k}" for k in BUDGET_KEYS if k not in model.get("budget", {})]
    missing += [f"inbox_horizons.{k}" for k in HORIZONS if k not in model.get("inbox_horizons", {})]
    missing += [f"lists[{i}].{k}" for i, row in enumerate(model.get("lists", []))
                for k in ("id", "name", "counted", "work") if k not in row]
    if missing:
        raise PlanningError(f"registry model is missing {', '.join(missing)}; update the vault record, do not guess")
    return model


def load_pages(paths: list[Path]) -> list[dict[str, Any]]:
    """Tasks from the saved pages of one list_items read, refusing a set with a page missing."""
    rows: dict[str, dict[str, Any]] = {}
    unfinished = 0
    for path in paths:
        page = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise PlanningError(f"{path.name} has no 'items' array")
        unfinished += bool(page.get("nextPageToken"))
        rows.update({str(row["id"]): row for row in page["items"]})
    if unfinished != len(paths) - 1:
        raise PlanningError(f"the saved files are not one complete read: {len(paths)} file(s), {unfinished} with more "
                            "to follow; save every page of a single query")
    return list(rows.values())


def load_schedule(path: Path) -> list[dict[str, Any]]:
    page = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(page, dict) or not isinstance(page.get("scheduleItems"), list):
        raise PlanningError(f"{path.name} has no 'scheduleItems' array")
    return [row for row in page["scheduleItems"] if row.get("itemType") == "task" and not row.get("allDay")]


def day_of(block: dict[str, Any]) -> dt.date:
    return dt.date.fromisoformat(block["startTime"][:10])


def hours(minutes: float) -> float:
    return round(minutes / 60, 2)


def bare(title: Any) -> str:
    """A title without the emoji that marks its life area."""
    return re.sub(r"^[^\w‘’“”\"'(\[]+", "", str(title or "")).strip()


def block_minutes(row: dict[str, Any]) -> float:
    return (dt.datetime.fromisoformat(row["endTime"]) - dt.datetime.fromisoformat(row["startTime"])).total_seconds() / 60


def size(row: dict[str, Any]) -> float:
    """A task's whole estimate. A fixed-time task has times and no estimate."""
    if row.get("durationMinutes") is not None:
        return row["durationMinutes"]
    begin, end = when(row, "startDateTime"), when(row, "endDateTime")
    if not begin or not end:
        raise PlanningError(f"task {row['id']!r} has neither an estimate nor times")
    return (end - begin).total_seconds() / 60


def work_left(row: dict[str, Any]) -> float:
    return max(size(row) - (row.get("progressMinutes") or 0), 0)


def when(row: dict[str, Any], key: str) -> dt.datetime | None:
    return dt.datetime.fromisoformat(row[key][:19]) if row.get(key) else None


class Tasks:
    """Every saved task by ID, with the registry's view of its list."""

    def __init__(self, model: dict[str, Any], opened: list[dict[str, Any]], completed: list[dict[str, Any]]):
        self.lists = {str(row["id"]): row for row in model["lists"]}
        self.names = {row["name"]: row for row in model["lists"]}
        self.uncounted = {bare(title) for title in model["uncounted_titles"]}
        self.rows = {str(row["id"]): row for row in completed + opened}
        unknown = sorted({str(row.get("listId")) for row in opened} - set(self.lists) - {"inbox"})
        if unknown:
            raise PlanningError(f"list {', '.join(unknown)} is not in the registry; update the vault record, do not guess")

    def counted(self, row: dict[str, Any], list_id: str | None = None) -> bool:
        owner = self.lists.get(list_id or str(row.get("listId")))
        return bool(owner and owner["counted"]) and bare(row.get("title")) not in self.uncounted

    def brief(self, row: dict[str, Any], **extra: Any) -> dict[str, Any]:
        owner = self.lists.get(str(row.get("listId")))
        return {"id": str(row["id"]), "title": row.get("title"), "list": owner["name"] if owner else "Inbox", **extra}


def week_report(model: dict[str, Any], tasks: Tasks, schedule: list[dict[str, Any]], start: dt.date,
                changes: dict[str, Any] | None = None, today: dt.date | None = None) -> dict[str, Any]:
    changes, today = changes or {}, today or start
    extra = set(changes) - {"choose", "estimates", "return", "skip", "new"}
    if extra:
        raise PlanningError(f"unknown change {', '.join(sorted(extra))}")
    choose, estimates = changes.get("choose", {}), changes.get("estimates", {})
    returned = {str(i) for i in changes.get("return", [])}
    skip = {str(k): set(v) for k, v in changes.get("skip", {}).items()}
    for task_id in [*choose, *estimates, *returned, *skip]:
        row = tasks.rows.get(str(task_id))
        if not row or row.get("completed"):
            raise PlanningError(f"task {task_id!r} is not in the open tasks")
        if (task_id in choose) != (str(row["listId"]) == "inbox") and (task_id in choose or task_id in returned):
            raise PlanningError(f"task {task_id!r}: only an Inbox task can be chosen, and only a listed one returned")
        if task_id in returned and row.get("recurrenceRule"):
            raise PlanningError(f"{task_id!r} is a repeat; a repeat in the Inbox never comes up again")

        if task_id in skip and not row.get("recurrenceRule"):
            raise PlanningError(f"{task_id!r} is not a repeat; return it to the Inbox instead")

    by_list: dict[str, float] = {}
    repeats: dict[str, dict[str, Any]] = {}
    one_offs: dict[str, dict[str, Any]] = {}
    late: dict[str, dict[str, Any]] = {}
    unread, skipped = [], set()

    def add(row: dict[str, Any], owner: str, minutes: float) -> None:
        by_list[owner] = by_list.get(owner, 0) + minutes
        group = repeats if row.get("recurrenceRule") else one_offs
        entry = group.setdefault(str(row["id"]), {**tasks.brief(row), "list": owner, "minutes": 0})
        entry["minutes"] += minutes

    placed = set()
    for block in schedule:
        if not start <= day_of(block) < start + dt.timedelta(days=7):
            continue
        row = tasks.rows.get(str(block["itemId"]))
        if not row:
            unread.append({"id": str(block["itemId"]), "title": block.get("title")})
            continue
        if row.get("completed") or block.get("thisPartCompleted"):
            continue  # ticked work is the other report's
        placed.add(str(row["id"]))
        occurrence = block.get("occurrenceDate")
        if occurrence in skip.get(str(row["id"]), ()):
            skipped.add((str(row["id"]), occurrence))
            continue
        due = occurrence if row.get("recurrenceRule") else row.get("dueDateTime")
        if due and (block["endTime"] > due if len(due) > 10 else block["startTime"][:10] > due):
            late[f"{row['id']} {occurrence}"] = tasks.brief(row, due=due, placed_until=block["endTime"])
        if str(row["id"]) not in returned and str(row["id"]) not in estimates and tasks.counted(row):
            add(row, tasks.lists[str(row["listId"])]["name"], block_minutes(block))
    unused = [f"{i} on {d}" for i, dates in skip.items() for d in sorted(dates) if (i, d) not in skipped]
    if unused:
        raise PlanningError(f"no block this week to skip: {', '.join(unused)}")
    for task_id, minutes in estimates.items():
        row = tasks.rows[task_id]
        if not isinstance(minutes, (int, float)) or minutes <= 0:
            raise PlanningError(f"estimate for {task_id!r} must be minutes above zero")
        if row.get("recurrenceRule"):
            raise PlanningError(f"{task_id!r} is a repeat; change its estimate in FlowSavvy, then read the week again")
        if task_id not in returned and task_id not in choose and tasks.counted(row):
            add(row, tasks.lists[str(row["listId"])]["name"], minutes)
    for task_id, name in choose.items():
        row = tasks.rows[task_id]
        add_to(tasks, name)
        if tasks.counted(row, str(tasks.names[name]["id"])):
            add(row, name, estimates.get(task_id, work_left(row)))
    for index, new in enumerate(changes.get("new", [])):
        add_to(tasks, new.get("list"))
        if not new.get("title") or not isinstance(new.get("minutes"), (int, float)):
            raise PlanningError(f"new task {index + 1} needs a title and minutes")
        row = {"id": f"new-{index + 1}", "title": new["title"]}
        if tasks.counted(row, str(tasks.names[new["list"]]["id"])):
            add(row, new["list"], new["minutes"])

    budget, total = model["budget"], sum(by_list.values())
    horizon = {name: [] for name in model["inbox_horizons"].values()}
    flags: dict[str, list[Any]] = {k: [] for k in ("not_in_week", "overdue_work", "inbox_deadlines", "inbox_repeats",
                                                    "no_area", "ageing")}
    soon = dt.datetime.combine(start + dt.timedelta(days=model["at_risk_days"]), dt.time())
    old = (today - dt.timedelta(weeks=model["ageing_weeks"])).isoformat()
    for row in tasks.rows.values():
        if row.get("completed"):
            continue
        due, owner = when(row, "dueDateTime"), tasks.lists.get(str(row["listId"]))
        if owner and owner["work"]:
            if due and due.date() < today:
                flags["overdue_work"].append(tasks.brief(row, due=row["dueDateTime"]))
            continue
        if not owner:
            horizon[model["inbox_horizons"][row["priority"]]].append(
                {"id": str(row["id"]), "title": row["title"], "minutes": work_left(row)})
            if row.get("recurrenceRule"):
                flags["inbox_repeats"].append(tasks.brief(row))
            if due and due < soon:
                flags["inbox_deadlines"].append(tasks.brief(row, due=row["dueDateTime"]))
            kept = re.findall(r"Kept: (\d{4}-\d\d-\d\d)", str(row.get("notes") or ""))
            if max([row["dateCreated"][:10], *kept]) < old and not due:
                flags["ageing"].append(tasks.brief(row, since=max([row["dateCreated"][:10], *kept])))
        elif owner["counted"] and row.get("isAutoScheduled") and not row.get("recurrenceRule") \
                and str(row["id"]) not in placed | returned:
            start_after = when(row, "canBeStartedAt")
            if not start_after or start_after < soon:
                flags["not_in_week"].append(tasks.brief(row, due=row.get("dueDateTime")))
        if (not owner or owner["counted"]) and bare(row["title"]) == str(row["title"]).strip():
            flags["no_area"].append(tasks.brief(row))

    def rows(group: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        return [{**{k: v for k, v in row.items() if k != "minutes"}, "hours": hours(row["minutes"])} for row in group.values()]

    return {"week": {"start": start.isoformat(), "end": (start + dt.timedelta(days=6)).isoformat()},
            "weekly_hours": budget["weekly_hours"], "total_hours": hours(total),
            "left_hours": round(budget["weekly_hours"] - total / 60, 2),
            "by_list": {name: hours(minutes) for name, minutes in by_list.items()},
            "capped_over_by": round(max(by_list.get(budget["capped_list"], 0) / 60 - budget["capped_hours"], 0), 2),
            "repeats": rows(repeats), "one_offs": rows(one_offs), "late": list(late.values()), "unread": unread, **flags,
            "inbox": horizon}


def add_to(tasks: Tasks, name: Any) -> None:
    if name not in tasks.names:
        raise PlanningError(f"{name!r} is not a list in the registry")


def done_report(model: dict[str, Any], tasks: Tasks, schedule: list[dict[str, Any]], start: dt.date) -> dict[str, Any]:
    """Each ticked task once at its estimate: a tick reshapes its blocks, so their length is not the work done."""
    end = start + dt.timedelta(days=7)
    counted: dict[str, dict[str, Any]] = {}
    parts: dict[str, float] = {}
    earlier: dict[str, float] = {}
    unread, work, outside = [], set(), set()
    ticked = [block for block in schedule if block.get("completed") or block.get("thisPartCompleted")]
    finished_later = {str(block["itemId"]) for block in ticked if day_of(block) >= end}
    starts = {(str(block["itemId"]), block["startTime"][:16]) for block in ticked}

    def runs_on(block: dict[str, Any]) -> bool:
        """Whether midnight cut one tick in two here. Its first half belongs to the day after."""
        return block["endTime"][11:16] == "00:00" and (str(block["itemId"]), block["endTime"][:16]) in starts

    for block in ticked:
        if day_of(block) < start and not (day_of(block) == start - dt.timedelta(days=1) and runs_on(block)):
            earlier[str(block["itemId"])] = earlier.get(str(block["itemId"]), 0) + block_minutes(block)
    for block in ticked:
        if not start <= day_of(block) < end:
            continue
        row, task_id = tasks.rows.get(str(block["itemId"])), str(block["itemId"])
        if not row:
            unread.append({"id": task_id, "title": block.get("title")})
        elif tasks.lists.get(str(row["listId"]), {}).get("work"):
            work.add(task_id)
        elif bare(row["title"]) in tasks.uncounted or not (str(row["listId"]) == "inbox" or tasks.counted(row)):
            outside.add(task_id)
        elif row.get("completed"):
            if task_id not in finished_later:
                counted[task_id] = tasks.brief(row, hours=hours(max(size(row) - earlier.get(task_id, 0), 0)))
            elif not (day_of(block) == end - dt.timedelta(days=1) and runs_on(block)):
                parts[task_id] = parts.get(task_id, 0) + block_minutes(block)  # next week counts the rest
        else:
            parts[task_id] = parts.get(task_id, 0) + block_minutes(block)  # one part of a split task
    for task_id, minutes in parts.items():
        counted[task_id] = tasks.brief(tasks.rows[task_id], hours=hours(minutes), part_done=True)
    return {"week": {"start": start.isoformat(), "end": (start + dt.timedelta(days=6)).isoformat()},
            "weekly_hours": model["budget"]["weekly_hours"],
            "completed_hours": round(sum(row["hours"] for row in counted.values()), 2), "counted": list(counted.values()),
            "work_ticks": len(work), "uncounted_ticks": len(outside), "unread": unread}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("week", "done"):
        sub = commands.add_parser(name)
        sub.add_argument("--registry", type=Path, required=True)
        sub.add_argument("--start", type=dt.date.fromisoformat, required=True)
        sub.add_argument("--open", type=Path, nargs="+", required=True)
        sub.add_argument("--completed", type=Path, nargs="+", required=True)
        sub.add_argument("--schedule", type=Path, required=True)
        sub.add_argument("--weekly-hours", type=float)
        if name == "week":
            sub.add_argument("--changes", type=Path)
            sub.add_argument("--today", type=dt.date.fromisoformat)
    args = parser.parse_args(argv)
    try:
        model = load_model(args.registry)
        if args.start.weekday():
            raise PlanningError("--start must be a Monday")
        if args.weekly_hours is not None:
            if args.weekly_hours <= 0:
                raise PlanningError("--weekly-hours must be above zero")
            model["budget"]["weekly_hours"] = args.weekly_hours
        tasks = Tasks(model, load_pages(args.open), load_pages(args.completed))
        schedule = load_schedule(args.schedule)
        if args.command == "week":
            changes = json.loads(args.changes.read_text(encoding="utf-8")) if args.changes else None
            report = week_report(model, tasks, schedule, args.start, changes, args.today)
        else:
            report = done_report(model, tasks, schedule, args.start)
    except (PlanningError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
