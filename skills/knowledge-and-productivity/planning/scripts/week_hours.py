#!/usr/bin/env python3
"""Offline arithmetic for the planning skill: planned hours, completed hours and free time.

Reads JSON the agent saved from the connected Todoist and calendar tools, and the planning model
from the vault's registry note. It never calls a service, writes a file or holds a personal rule.

  week  --registry NOTE --start MONDAY --tasks FILE [FILE...] [--chosen FILE] [--weekly-hours N]
        Hours of the week's repeats plus the chosen one-offs, against the planned hours.
  done  --registry NOTE --start MONDAY --activity FILE [FILE...] [--weekly-hours N]
        Hours of tasks ticked that week, counting each at its estimate.
  room  --registry NOTE --start DAY [--days N] --busy FILE [FILE...] [--tasks FILE...]
        [--leave DAY...]
        Free time inside the personal hours, less events and tasks that have a clock time.
        With --tasks it also takes out personal repeats due that day without a clock time (left_hours).
        --leave names days off work, which get Saturday's hours.

--chosen is a JSON object of task ID to estimate ("45m", or null to use Todoist's), and replaces the
chosen label, so a proposal can be added up before anything is written. A task that does not exist yet
goes in under any unused key as {"title": "...", "priority": "p2", "estimate": "45m"}.

--weekly-hours is the figure in force when a weekly note has changed it from the registry's.
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
MODEL_KEYS = ("timezone", "chosen_label", "quadrants", "budget", "personal_hours", "work_projects",
              "uncounted_titles", "split_repeat_note")
BUDGET_KEYS = ("weekly_hours", "wants_hours")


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
    missing += [f"personal_hours.{d}" for d in DAYS if d not in model.get("personal_hours", {})]
    if missing:
        raise PlanningError(f"registry model is missing {', '.join(missing)}; update the vault record, do not guess")
    return model


def load_pages(paths: list[Path], key: str) -> list[dict[str, Any]]:
    """Rows from the saved pages of one read, refusing a set with a page missing."""
    rows: dict[str, dict[str, Any]] = {}
    unfinished = 0
    for path in paths:
        page = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(page, dict) or not isinstance(page.get(key), list):
            raise PlanningError(f"{path.name} has no {key!r} array")
        unfinished += bool(page.get("hasMore") or page.get("nextPageToken"))
        for index, row in enumerate(page[key]):
            rows[str(row.get("id") or f"{path}:{index}")] = row
    if unfinished != len(paths) - 1:
        raise PlanningError(f"the saved {key} files are not one complete read: {len(paths)} file(s), {unfinished} with "
                            "more to follow; save every page of a single query")
    return list(rows.values())


def minutes(value: Any) -> int | None:
    """Todoist's estimate text ("1h30m", "1.5h", "45m") in minutes; None when there is none."""
    if value is None or value == "":
        return None
    match = re.fullmatch(r"(?:(\d+(?:\.\d+)?)h)?(?:(\d+)m)?", str(value).replace(" ", ""))
    if not match:
        raise PlanningError(f"estimate {value!r} is not hours and minutes")
    return round(float(match.group(1) or 0) * 60) + int(match.group(2) or 0)


def hours(total: float) -> float:
    return round(total / 60, 2)


def _month_day(year: int, month: int, day: int) -> dt.date:
    return dt.date(year, month, min(day, calendar.monthrange(year, month)[1]))


def occurrences(rule: str, due: dt.date, start: dt.date, end: dt.date) -> list[dt.date] | None:
    """Dates a repeat falls on from its next due date, within start to end. None if the rule is not understood.

    The due date always counts, since rescheduling can move it off the rule's usual day."""
    found = _rule_dates(rule, due, start, end)
    return found if found is None or not start <= due <= end else sorted({due, *found})


def _rule_dates(rule: str, due: dt.date, start: dt.date, end: dt.date) -> list[dt.date] | None:
    text = re.sub(r"\s+at\s+\d.*$", "", rule.lower().replace("every!", "every")).strip()
    span = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    span = [day for day in span if day >= due]
    if text in ("every day", "daily"):
        return span
    if match := re.fullmatch(r"every (other|\d+) days?", text):
        step = 2 if match.group(1) == "other" else int(match.group(1))
        return [day for day in span if (day - due).days % step == 0]
    if text in ("every weekday", "every workday"):
        return [day for day in span if day.weekday() < 5]
    if match := re.fullmatch(r"every last (\w+)", text):
        weekday = _weekday(match.group(1))
        if weekday is not None:
            return [d for d in span if d.weekday() == weekday and (d + dt.timedelta(days=7)).month != d.month]
    if match := re.fullmatch(r"every (\d{1,2})(?:st|nd|rd|th)?", text):
        return [d for d in span if d == _month_day(d.year, d.month, int(match.group(1)))]
    if match := re.fullmatch(r"every (\d{1,2}) ([a-z]{3})[a-z]*", text):
        if match.group(2) in MONTHS:
            month = MONTHS.index(match.group(2)) + 1
            return [d for d in span if d == _month_day(d.year, month, int(match.group(1)))]
    if match := re.fullmatch(r"every (other )?(.+)", text):
        named = [_weekday(part) for part in re.split(r"\s*(?:,|and)\s*", match.group(2))]
        if None not in named:
            monday = due - dt.timedelta(days=due.weekday())
            step = 2 if match.group(1) else 1
            return [d for d in span if d.weekday() in named and ((d - monday).days // 7) % step == 0]
    return None


def _weekday(word: str) -> int | None:
    return next((i for i, day in enumerate(DAYS) if len(word) >= 3 and day.startswith(word)), None)


def _date(row: dict[str, Any], key: str) -> dt.date | None:
    value = row.get(key)
    return dt.date.fromisoformat(value[:10]) if value else None


def _note(row: dict[str, Any]) -> str:
    return row.get("description") or row.get("descriptionPreview") or ""


def _is_work(model: dict[str, Any], row: dict[str, Any], key: str = "projectId") -> bool:
    return str(row.get(key)) in {str(project["id"]) for project in model["work_projects"]}


def week_report(model: dict[str, Any], tasks: list[dict[str, Any]], start: dt.date,
                chosen: dict[str, Any] | None = None) -> dict[str, Any]:
    end = start + dt.timedelta(days=6)
    label, uncounted = model["chosen_label"], set(model["uncounted_titles"])
    known = {str(row["id"]): row for row in tasks}
    new = []
    for key, value in (chosen or {}).items():
        if isinstance(value, dict):
            if key in known or not value.get("title") or value.get("priority") not in model["quadrants"]:
                raise PlanningError(f"new task {key!r} needs an unused key, a title and a priority")
            new.append({"id": key, "content": value["title"], "priority": value["priority"], "duration": value.get("estimate")})
        elif key not in known:
            raise PlanningError(f"chosen task {key!r} is not in the saved read; give a new task a title, priority and estimate")
        elif known[key].get("recurring"):
            raise PlanningError(f"{key!r} is a repeat, which is never chosen; add its one-off as a new task")
    chosen = {k: v for k, v in chosen.items() if not isinstance(v, dict)} if chosen is not None else None
    proposed = {row["id"] for row in new}
    out: dict[str, Any] = {k: [] for k in ("repeats", "starting_repeats", "chosen", "missing_estimates",
                                           "deadlines_not_chosen", "work_flags", "unread_rules")}
    quadrants = {name: 0 for name in model["quadrants"].values()}
    repeat_total = chosen_total = 0
    for row in tasks + new:
        task_id, title, due = str(row["id"]), row.get("content"), _date(row, "dueDate")
        deadline = _date(row, "deadlineDate")
        item = {"id": task_id, "title": title, "quadrant": model["quadrants"].get(row.get("priority", "p4"))}
        if _is_work(model, row):
            late = next((d for d in (deadline, due) if d and d < start), None)
            if late:
                out["work_flags"].append({**item, "date": late.isoformat()})
            continue
        if row.get("recurring"):
            if due and model["split_repeat_note"].lower() in _note(row).lower():
                if due <= end:
                    out["starting_repeats"].append({**item, "starts": due.isoformat(), "note": _note(row),
                                                    "estimate": row.get("duration")})
                continue
            days = occurrences(row["recurring"], due or start, start, end)
            if days is None:
                out["unread_rules"].append({**item, "rule": row["recurring"]})
                continue
            if not days or title in uncounted:
                continue
            each = minutes(row.get("duration"))
            if each is None:
                out["missing_estimates"].append(item)
            total = (each or 0) * len(days)
            repeat_total += total
            quadrants[item["quadrant"]] += total
            out["repeats"].append({**item, "times": len(days), "hours": hours(total)})
            continue
        picked = task_id in proposed or task_id in chosen if chosen is not None else label in (row.get("labels") or [])
        if picked:
            override = chosen.get(task_id) if chosen else None
            each = minutes(override or row.get("duration"))
            if title in uncounted:
                each = 0  # never counted when ticked, so never counted when planned
            if each is None:
                out["missing_estimates"].append(item)
            chosen_total += each or 0
            quadrants[item["quadrant"]] += each or 0
            out["chosen"].append({**item, "hours": hours(each or 0), "date": row.get("dueDate"),
                                  "deadline": row.get("deadlineDate")})
        elif deadline and deadline <= end + dt.timedelta(days=1):
            out["deadlines_not_chosen"].append({**item, "deadline": deadline.isoformat(),
                                                "estimate": row.get("duration")})
    weekly, total = model["budget"]["weekly_hours"], repeat_total + chosen_total
    wants = quadrants.get(model["quadrants"].get("p4"), 0)
    return {"week": {"start": start.isoformat(), "end": end.isoformat()}, "weekly_hours": weekly,
            "repeat_hours": hours(repeat_total), "chosen_hours": hours(chosen_total), "total_hours": hours(total),
            "left_hours": round(weekly - total / 60, 2), "by_quadrant": {k: hours(v) for k, v in quadrants.items()},
            "wants_over_by": round(max(wants / 60 - model["budget"]["wants_hours"][1], 0), 2), **out}


def done_report(model: dict[str, Any], events: list[dict[str, Any]], start: dt.date) -> dict[str, Any]:
    zone, end = ZoneInfo(model["timezone"]), start + dt.timedelta(days=6)
    ticks: dict[str, list[dict[str, Any]]] = {}
    for event in sorted(events, key=lambda e: e["eventDate"]):
        if event.get("eventType") == "completed":
            ticks.setdefault(str(event["objectId"]), []).append(event)
        elif event.get("eventType") == "uncompleted" and ticks.get(str(event["objectId"])):
            ticks[str(event["objectId"])].pop()
    counted, unestimated, total, work, outside = [], [], 0, 0, 0
    for event in (e for found in ticks.values() for e in found):
        when = dt.datetime.fromisoformat(event["eventDate"].replace("Z", "+00:00")).astimezone(zone).date()
        if not start <= when <= end:
            continue
        data = event.get("extraData") or {}
        title, length = data.get("content"), data.get("duration")
        length = length * (1440 if data.get("durationUnit") == "day" else 1) if length else 0
        if _is_work(model, event, "parentProjectId"):
            work += 1
        elif title in model["uncounted_titles"]:
            outside += 1
        else:
            total += length
            counted.append({"id": str(event["objectId"]), "title": title, "day": when.isoformat(), "hours": hours(length)})
            if not length:
                unestimated.append(title)
    return {"week": {"start": start.isoformat(), "end": end.isoformat()}, "completed_hours": hours(total),
            "weekly_hours": model["budget"]["weekly_hours"], "counted": counted, "without_estimate": unestimated,
            "work_ticks": work, "uncounted_ticks": outside}


def _union(blocks: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for start, end in sorted(block for block in blocks if block[1] > block[0]):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _clock(value: str) -> int:
    hour, minute = value.split(":")
    return int(hour) * 60 + int(minute)


def room_report(model: dict[str, Any], events: list[dict[str, Any]], start: dt.date, days: int = 7,
                tasks: list[dict[str, Any]] | None = None, leave: list[dt.date] | None = None) -> dict[str, Any]:
    zone, end = ZoneInfo(model["timezone"]), start + dt.timedelta(days=days - 1)
    spans = []
    untimed: dict[dt.date, int] = {}
    unread, missing = [], []
    for event in events:
        first, last = event.get("start", {}).get("dateTime"), event.get("end", {}).get("dateTime")
        if not first or not last or event.get("status") == "cancelled" or "FREE" in str(event.get("availability")):
            continue  # all-day and free events are markers, not busy time
        spans.append(tuple(dt.datetime.fromisoformat(v.replace("Z", "+00:00")).astimezone(zone).replace(tzinfo=None)
                           for v in (first, last)))
    for row in tasks or []:
        due, length = row.get("dueDate"), minutes(row.get("duration"))
        if not due:
            continue
        timed, first_day = "T" in due, dt.date.fromisoformat(due[:10])
        if not timed and (_is_work(model, row) or not row.get("recurring")
                          or model["split_repeat_note"].lower() in _note(row).lower()):
            continue
        found = occurrences(row["recurring"], first_day, start, end) if row.get("recurring") else [first_day]
        if found is None:
            unread.append({"id": str(row["id"]), "title": row.get("content"), "rule": row["recurring"]})
            found = [first_day]  # the next date is known even when the rule is not
        found = [day for day in found if start <= day <= end]
        if found and length is None:
            missing.append({"id": str(row["id"]), "title": row.get("content")})
        if not found or not length:
            continue
        if not timed:
            for day in found:
                untimed[day] = untimed.get(day, 0) + length
            continue
        # Connector due times are local wall-clock times, whatever suffix they carry.
        clock = dt.time.fromisoformat(due[11:16])
        for day in found:
            begin = dt.datetime.combine(day, clock)
            spans.append((begin, begin + dt.timedelta(minutes=length)))
    result = []
    for offset in range(days):
        day = start + dt.timedelta(days=offset)
        midnight = dt.datetime.combine(day, dt.time())
        busy = _union([(max(0, int((a - midnight).total_seconds() // 60)), min(1440, int((b - midnight).total_seconds() // 60)))
                       for a, b in spans])
        gaps = []
        name = "saturday" if day in (leave or []) and day.weekday() < 5 else DAYS[day.weekday()]
        for window in model["personal_hours"][name]:
            cursor, close = _clock(window[0]), _clock(window[1]) or 1440
            for a, b in busy:
                if b <= cursor or a >= close:
                    continue
                if a > cursor:
                    gaps.append((cursor, a))
                cursor = max(cursor, b)
            if cursor < close:
                gaps.append((cursor, close))
        free = sum(b - a for a, b in gaps)
        result.append({"day": day.isoformat(), "free_hours": hours(free), "untimed_repeat_hours": hours(untimed.get(day, 0)),
                       "left_hours": hours(free - untimed.get(day, 0)),
                       "gaps": [f"{a // 60:02d}:{a % 60:02d}-{b // 60:02d}:{b % 60:02d}" for a, b in gaps]})
    return {"free_hours": round(sum(d["free_hours"] for d in result), 2), "days": result,
            "unread_rules": unread, "missing_estimates": missing}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("week", "done", "room"):
        sub = commands.add_parser(name)
        sub.add_argument("--registry", type=Path, required=True)
        sub.add_argument("--start", type=dt.date.fromisoformat, required=True)
        if name != "done":
            sub.add_argument("--tasks", type=Path, nargs="+", required=name == "week", default=[])
        if name == "week":
            sub.add_argument("--chosen", type=Path)
            sub.add_argument("--weekly-hours", type=float)
        elif name == "done":
            sub.add_argument("--activity", type=Path, nargs="+", required=True)
            sub.add_argument("--weekly-hours", type=float)
        else:
            sub.add_argument("--busy", type=Path, nargs="+", required=True)
            sub.add_argument("--days", type=int, default=7)
            sub.add_argument("--leave", type=dt.date.fromisoformat, nargs="+")
    args = parser.parse_args(argv)
    try:
        model = load_model(args.registry)
        if args.command != "room" and args.start.weekday():
            raise PlanningError("--start must be a Monday")
        if getattr(args, "weekly_hours", None) is not None:
            if args.weekly_hours <= 0:
                raise PlanningError("--weekly-hours must be above zero")
            model["budget"]["weekly_hours"] = args.weekly_hours
        if args.command == "week":
            chosen = json.loads(args.chosen.read_text(encoding="utf-8")) if args.chosen else None
            report = week_report(model, load_pages(args.tasks, "tasks"), args.start, chosen)
        elif args.command == "done":
            report = done_report(model, load_pages(args.activity, "events"), args.start)
        else:
            # Each calendar is its own complete read, so pages are checked one file at a time.
            events = [event for path in args.busy for event in load_pages([path], "events")]
            tasks = load_pages(args.tasks, "tasks") if args.tasks else None
            report = room_report(model, events, args.start, args.days, tasks, args.leave)
    except (PlanningError, OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
