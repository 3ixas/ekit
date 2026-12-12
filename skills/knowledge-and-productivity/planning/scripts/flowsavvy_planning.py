#!/usr/bin/env python3
"""FlowSavvy helper for the planning skill: safe reads, guarded writes and private review state.

Reads the planning model from the vault (`99 System/system-config.json` → `planning_workflow`
and the registry note it names); carries no personal numbers, list names or rules.

Commands (all print JSON on stdout; errors go to stderr with exit status 1):
  dry-run   --vault V [--today D] [--backing FILE] [--fixture FILE] [--markdown]
            Read-only Sunday report inputs and a proposal at or under the planned hours.
  tomorrow  --vault V [--today D] [--fixture FILE]
            Read-only inputs for "plan tomorrow".
  apply     --vault V            Run agreed FlowSavvy writes, one at a time, from a JSON array on stdin.
  state show   --vault V         Show the review state (version 0 is migrated in memory only).
  state update --vault V         Apply a JSON array of state operations from stdin, under a lock.

The API key is read from the macOS Keychain item `flowsavvy-api-key`, or, when that is
unavailable, from the file named by FLOWSAVVY_API_KEY_FILE. It is never printed, logged or stored.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable, Iterable
from zoneinfo import ZoneInfo

BASE_URL = "https://my.flowsavvy.app"
KEYCHAIN_SERVICE = "flowsavvy-api-key"
KEY_FILE_ENV = "FLOWSAVVY_API_KEY_FILE"
INBOX = "inbox"
LEVELS = ("low", "normal", "high", "asap")
RANK = {level: index for index, level in enumerate(LEVELS)}
# Read-only fields of the public Task schema; a PUT body must not carry them.
READ_ONLY = {"itemType", "cancelledOccurrenceDates", "dateCreated", "id", "lastModified",
             "occurrenceDate", "parentItemId", "url", "completed"}
WRITABLE = {"bufferAfterMinutes", "bufferBeforeMinutes", "customColor", "notes", "recurrenceRule",
            "timeZone", "title", "blockedByIds", "blocksIds", "canBeStartedAt", "dueDateTime",
            "durationMinutes", "endDateTime", "isAutoIgnored", "isAutoScheduled", "listId",
            "minLengthMinutes", "priority", "progressMinutes", "schedulingHoursId", "startDateTime"}
ITEMS_MIN_INTERVAL = 2.0  # GET /api/items allows 30 calls a minute
PAGE_LIMIT = 200
MAX_RETRIES = 5
CONFIG_KEYS = ("task_authority", "registry", "review_state", "weekly_note_root", "timezone")
MODEL_KEYS = ("lists", "budget", "dated_inbox_window_days", "inbox_ageing_weeks", "do_asap_max_age_days",
              "rollovers_before_review", "uncounted_repeat_titles", "high_personal_repeat_titles")
BUDGET_KEYS = ("weekly_hours", "planned_hours", "lower_to_weekly_hours", "lower_after_weeks_under_planned",
               "raise_allowed_after_weeks_at_weekly")
WHOLE_NUMBER_KEYS = ("dated_inbox_window_days", "inbox_ageing_weeks", "do_asap_max_age_days", "rollovers_before_review")


class PlanningError(Exception):
    """A refusal or failure the agent must report rather than work around."""


# --------------------------------------------------------------------------- configuration

def _require(mapping: Any, keys: Iterable[str], where: str) -> None:
    if not isinstance(mapping, dict):
        raise PlanningError(f"{where} must be a JSON object")
    missing = [key for key in keys if key not in mapping]
    if missing:
        raise PlanningError(f"{where} is missing {', '.join(missing)}; update the vault record, do not guess")


def _vault_path(vault: Path, value: Any, key: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise PlanningError(f"planning_workflow.{key} must be a non-empty path")
    path = Path(value)
    return path if path.is_absolute() else vault / path


def load_config(vault: Path) -> dict[str, Any]:
    config_path = vault / "99 System" / "system-config.json"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise PlanningError(f"vault configuration not found at {config_path}") from None
    except json.JSONDecodeError as exc:
        raise PlanningError(f"vault configuration is not valid JSON: {exc}") from None
    workflow = config.get("planning_workflow") if isinstance(config, dict) else None
    _require(workflow, CONFIG_KEYS, "planning_workflow")
    if str(workflow["task_authority"]).strip().lower() != "flowsavvy":
        raise PlanningError("planning_workflow.task_authority is not FlowSavvy; this helper only serves a FlowSavvy review")
    try:
        ZoneInfo(workflow["timezone"])
    except Exception:
        raise PlanningError("planning_workflow.timezone is not a valid IANA time zone") from None
    return {
        "timezone": workflow["timezone"],
        "registry": _vault_path(vault, workflow["registry"], "registry"),
        "review_state": _vault_path(vault, workflow["review_state"], "review_state"),
        "weekly_note_root": _vault_path(vault, workflow["weekly_note_root"], "weekly_note_root"),
    }


def parse_registry(text: str) -> dict[str, Any]:
    """Return the JSON block under the "Machine-readable model" heading."""
    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        match = re.match(r"^(#{1,6})\s+Machine-readable model\s*$", line.strip())
        if match:
            start, level = index, len(match.group(1))
            break
    if start is None:
        raise PlanningError('registry note has no "Machine-readable model" heading')
    block: list[str] | None = None
    for line in lines[start + 1:]:
        heading = re.match(r"^(#{1,6})\s", line)
        if block is None and heading and len(heading.group(1)) <= level:
            break
        if block is None and re.match(r"^```json\s*$", line.strip()):
            block = []
        elif block is not None and line.strip() == "```":
            break
        elif block is not None:
            block.append(line)
    else:
        if block is not None:
            raise PlanningError("registry model block is not closed")
    if block is None:
        raise PlanningError('no ```json block under "Machine-readable model"')
    try:
        return json.loads("\n".join(block))
    except json.JSONDecodeError as exc:
        raise PlanningError(f"registry model is not valid JSON: {exc}") from None


def validate_model(model: Any) -> dict[str, Any]:
    _require(model, MODEL_KEYS, "registry model")
    lists = model["lists"]
    if not isinstance(lists, list) or not lists:
        raise PlanningError("registry model lists must be a non-empty array")
    names: set[str] = set()
    for entry in lists:
        _require(entry, ("name", "default_hours", "counted", "work"), "registry model list entry")
        if not isinstance(entry["name"], str) or not isinstance(entry["default_hours"], str):
            raise PlanningError("registry list name and default_hours must be strings")
        if type(entry["counted"]) is not bool or type(entry["work"]) is not bool:
            raise PlanningError(f"registry list {entry['name']!r}: counted and work must be true or false")
        if entry["counted"] and entry["work"]:
            raise PlanningError(f"registry list {entry['name']!r} cannot be both counted and work")
        if entry["name"] in names:
            raise PlanningError(f"registry list {entry['name']!r} is listed twice")
        names.add(entry["name"])
    budget = model["budget"]
    _require(budget, BUDGET_KEYS, "registry model budget")
    for key in BUDGET_KEYS:
        if type(budget[key]) not in (int, float) or budget[key] <= 0:
            raise PlanningError(f"registry budget {key} must be a positive number")
    if budget["planned_hours"] > budget["weekly_hours"]:
        raise PlanningError("registry budget planned_hours exceeds weekly_hours")
    for key in ("lower_after_weeks_under_planned", "raise_allowed_after_weeks_at_weekly"):
        if type(budget[key]) is not int:
            raise PlanningError(f"registry budget {key} must be a whole number")
    for key in WHOLE_NUMBER_KEYS:
        if type(model[key]) is not int or model[key] <= 0:
            raise PlanningError(f"registry {key} must be a positive whole number")
    for key in ("uncounted_repeat_titles", "high_personal_repeat_titles"):
        titles = model[key]
        if not isinstance(titles, list) or not all(isinstance(t, str) for t in titles):
            raise PlanningError(f"registry {key} must be an array of strings")
    return model


def load_model(registry: Path) -> dict[str, Any]:
    try:
        text = registry.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise PlanningError(f"registry note not found at {registry}") from None
    return validate_model(parse_registry(text))


# --------------------------------------------------------------------------- API key

def read_api_key(runner: Callable[..., Any] = subprocess.run, environ: dict[str, str] | None = None,
                 platform: str = sys.platform) -> str:
    environ = os.environ if environ is None else environ
    if platform == "darwin":
        try:
            result = runner(["security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-w"],
                            capture_output=True, text=True, check=False)
        except OSError:
            result = None
        if result is not None and result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    key_file = environ.get(KEY_FILE_ENV)
    if key_file:
        path = Path(key_file)
        try:
            if path.stat().st_mode & 0o077:
                raise PlanningError(f"{KEY_FILE_ENV} names a file other users can read; restrict it to the owner")
            value = path.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            raise PlanningError(f"{KEY_FILE_ENV} names a file that does not exist") from None
        if value:
            return value
        raise PlanningError(f"{KEY_FILE_ENV} names an empty file")
    raise PlanningError(f"no FlowSavvy API key: the Keychain item {KEYCHAIN_SERVICE!r} is unavailable and "
                        f"{KEY_FILE_ENV} is not set")


# --------------------------------------------------------------------------- transport and client

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse every redirect: urllib would otherwise resend the Authorization header to the new origin."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D102
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def urllib_transport(method: str, url: str, headers: dict[str, str], body: bytes | None) -> tuple[int, dict[str, str], bytes]:
    request = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with _OPENER.open(request, timeout=30) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as exc:
        with exc:
            return exc.code, dict(exc.headers or {}), exc.read()


def _rows(page: Any, key: str, what: str) -> list[dict[str, Any]]:
    """A response's row array. The API allows null for none; anything else that is not an array of objects stops."""
    if not isinstance(page, dict):
        raise PlanningError(f"{what} returned an unexpected shape")
    value = page.get(key)
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(row, dict) for row in value):
        raise PlanningError(f"{what} returned an unexpected shape")
    return value


class Client:
    """Serial FlowSavvy API client: one request at a time, paced and retried on 429."""

    def __init__(self, key: str, transport: Callable[..., tuple[int, dict[str, str], bytes]] = urllib_transport,
                 sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic,
                 base_url: str = BASE_URL):
        if not isinstance(key, str) or not key or any(not 0x21 <= ord(c) <= 0x7E for c in key):
            # http.client would otherwise raise an error that quotes the whole Authorization header.
            raise PlanningError("the FlowSavvy API key is empty or holds spaces or control characters; check the stored key")
        self._key = key
        self._transport = transport
        self._sleep = sleep
        self._clock = clock
        self._base = base_url
        self._last_items_call: float | None = None
        self.calls: list[tuple[str, str]] = []

    def __repr__(self) -> str:  # never expose the key
        return "Client(<key hidden>)"

    def request(self, method: str, path: str, params: dict[str, Any] | None = None, body: Any = None) -> Any:
        query = {k: ("true" if v is True else "false" if v is False else v) for k, v in (params or {}).items() if v is not None}
        url = self._base + path + ("?" + urllib.parse.urlencode(query) if query else "")
        payload = json.dumps(body).encode("utf-8") if body is not None else None
        headers = {"Authorization": f"Bearer {self._key}", "Accept": "application/json",
                   "User-Agent": "ekit-planning-helper"}
        if payload is not None:
            headers["Content-Type"] = "application/json"
        for attempt in range(MAX_RETRIES + 1):
            if method == "GET" and path == "/api/items":
                if self._last_items_call is not None:
                    wait = ITEMS_MIN_INTERVAL - (self._clock() - self._last_items_call)
                    if wait > 0:
                        self._sleep(wait)
                self._last_items_call = self._clock()
            self.calls.append((method, path + ("?" + urllib.parse.urlencode(query) if query else "")))
            status, response_headers, raw = self._transport(method, url, headers, payload)
            if status == 429 and attempt < MAX_RETRIES:
                retry_after = {k.lower(): v for k, v in response_headers.items()}.get("retry-after")
                try:
                    delay = float(retry_after) if retry_after is not None else 2.0 * 2 ** attempt
                except ValueError:
                    delay = 2.0 * 2 ** attempt
                self._sleep(min(max(delay, 1.0), 120.0))
                continue
            if status == 429:
                raise PlanningError(f"{method} {path}: still rate limited after {MAX_RETRIES} retries")
            if 300 <= status < 400:
                raise PlanningError(f"{method} {path} was redirected (HTTP {status}); redirects are refused so the key "
                                    f"is never sent elsewhere")
            if not 200 <= status < 300:
                raise PlanningError(f"{method} {path} failed with HTTP {status}")
            if not raw:
                return None
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                raise PlanningError(f"{method} {path} returned a body that is not JSON") from None
        raise PlanningError(f"{method} {path}: retries exhausted")  # pragma: no cover

    # Reads ---------------------------------------------------------------------------

    def items(self, **filters: Any) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        token: str | None = None
        seen: set[str] = set()
        while True:
            page = self.request("GET", "/api/items", {**filters, "limit": PAGE_LIMIT, "pageToken": token})
            rows.extend(_rows(page, "items", "GET /api/items"))
            token = page.get("nextPageToken")
            if not token:
                return rows
            if token in seen:
                raise PlanningError("GET /api/items repeated a page token; coverage is incomplete")
            seen.add(token)

    def lists(self) -> dict[str, Any]:
        value = self.request("GET", "/api/lists")
        if not isinstance(value, dict) or not isinstance(value.get("lists"), list):
            raise PlanningError("GET /api/lists returned an unexpected shape")
        return value

    def scheduling_hours(self) -> list[dict[str, Any]]:
        value = self.request("GET", "/api/scheduling-hours")
        hours = value.get("schedulingHours") if isinstance(value, dict) else None
        if not isinstance(hours, list):
            raise PlanningError("GET /api/scheduling-hours returned an unexpected shape")
        return hours

    def schedule(self, start: dt.date, end: dt.date) -> list[dict[str, Any]]:
        """Schedule entries for an inclusive date range, split into the API's 31-day windows."""
        entries: list[dict[str, Any]] = []
        cursor = start
        while cursor <= end:
            stop = min(end, cursor + dt.timedelta(days=30))
            value = self.request("GET", "/api/schedule", {"startDate": cursor.isoformat(), "endDate": stop.isoformat()})
            entries.extend(_rows(value, "scheduleItems", "GET /api/schedule"))
            cursor = stop + dt.timedelta(days=1)
        return entries

    def item(self, item_id: str) -> dict[str, Any]:
        """One non-repeating item. Never used for a series: it can return an edited occurrence instead."""
        value = self.request("GET", f"/api/items/{urllib.parse.quote(item_id, safe='')}")
        if not isinstance(value, dict):
            raise PlanningError(f"GET /api/items/{item_id} returned an unexpected shape")
        return value

    def put_task(self, item_id: str, body: dict[str, Any], scope: str | None = None, occurrence: str | None = None) -> Any:
        return self.request("PUT", f"/api/tasks/{urllib.parse.quote(item_id, safe='')}",
                            {"scope": scope, "occurrenceDate": occurrence}, body)


# --------------------------------------------------------------------------- guarded writes

def is_series(row: dict[str, Any]) -> bool:
    return bool(row.get("recurrenceRule")) and row.get("parentItemId") is None


def is_occurrence(row: dict[str, Any]) -> bool:
    return row.get("parentItemId") is not None


def _body(current: dict[str, Any], changes: dict[str, Any]) -> dict[str, Any]:
    unknown = set(changes) - WRITABLE
    if unknown:
        raise PlanningError(f"cannot change {', '.join(sorted(unknown))}: not a writable task field")
    if "priority" in changes and changes["priority"] not in LEVELS:
        raise PlanningError(f"priority must be one of {', '.join(LEVELS)}")
    body = {k: v for k, v in current.items() if k not in READ_ONLY}
    body.update(changes)
    return body


def _guard_inbox(row: dict[str, Any], body: dict[str, Any]) -> None:
    if body.get("listId") == INBOX and (body.get("recurrenceRule") or row.get("recurrenceRule")):
        raise PlanningError(f"refused: task {row.get('id')} repeats, and repeating series are never parked in the Inbox")


def _same_id(row: Any, item_id: Any) -> bool:
    """True when a row carries this ID. The API types IDs as strings; anything else, empty or null never matches."""
    return (isinstance(row, dict) and isinstance(row.get("id"), str) and isinstance(item_id, str)
            and row["id"] != "" and row["id"] == item_id)


def _compare(before_body: dict[str, Any], after: dict[str, Any], item_id: str) -> None:
    if not _same_id(after, item_id) or after.get("itemType", "task") != "task":
        raise PlanningError(f"the write to {item_id} was applied, but its read-back is not that task; stop and report")
    after_body = {k: v for k, v in after.items() if k not in READ_ONLY}
    keys = set(before_body) | set(after_body)
    differences = sorted(k for k in keys if before_body.get(k) != after_body.get(k))
    if differences:
        raise PlanningError(f"the write to {item_id} was applied, but its read-back differs from what was sent in "
                            f"{', '.join(differences)}; stop and report")


def update_task(client: Client, item_id: str, changes: dict[str, Any]) -> dict[str, Any]:
    """Whole-object update of a non-repeating task: read, change named fields, send all, read back."""
    current = client.item(item_id)
    if not _same_id(current, item_id):
        raise PlanningError(f"GET /api/items/{item_id} returned a different item; refusing to write")
    if current.get("itemType", "task") != "task":
        raise PlanningError(f"{item_id} is not a task")
    if current.get("recurrenceRule") or is_occurrence(current):
        raise PlanningError(f"{item_id} repeats; use a series edit built from the list read")
    body = _body(current, changes)
    _guard_inbox(current, body)
    client.put_task(item_id, body)
    after = client.item(item_id)
    _compare(body, after, item_id)
    return {"id": item_id, "changed": sorted(changes), "verified": True}


def series_row(rows: Iterable[dict[str, Any]], series_id: str) -> dict[str, Any]:
    matches = [r for r in rows if _same_id(r, series_id) and r.get("parentItemId") is None]
    if len(matches) != 1 or not matches[0].get("recurrenceRule"):
        raise PlanningError(f"series {series_id} not found as a repeating row (parentItemId null) in the list read")
    return matches[0]


def first_occurrence(row: dict[str, Any]) -> str:
    auto = row.get("isAutoScheduled")
    if auto is None:
        auto = row.get("startDateTime") is None
    field = "dueDateTime" if auto else "startDateTime"
    value = row.get(field)
    if not isinstance(value, str) or len(value) < 10:
        raise PlanningError(f"series {row.get('id')} has no {field} to anchor the edit")
    dt.date.fromisoformat(value[:10])
    return value[:10]


def series_edit(client: Client, series_id: str, changes: dict[str, Any],
                rows: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Edit a whole series from its list-read row, with scope thisAndFutureOccurrences at its first occurrence."""
    rows = client.items(itemType="task", completed=False) if rows is None else rows
    current = series_row(rows, series_id)
    body = _body(current, changes)
    _guard_inbox(current, body)
    occurrence = first_occurrence(current)
    client.put_task(series_id, body, scope="thisAndFutureOccurrences", occurrence=occurrence)
    after = series_row(client.items(itemType="task", completed=False), series_id)
    _compare(body, after, series_id)
    return {"id": series_id, "changed": sorted(changes), "occurrenceDate": occurrence, "verified": True}


def list_hours_id(live_list: dict[str, Any], registry_entry: dict[str, Any], hours_by_title: dict[Any, Any]) -> str | None:
    """A list's scheduling hours: its own FlowSavvy default, else the hours the registry names."""
    value = live_list.get("schedulingHoursId") or hours_by_title.get(registry_entry["default_hours"])
    return str(value) if value is not None else None


def resolve_list(client: Client, model: dict[str, Any], list_name: str) -> tuple[str, str, list[str]]:
    """Return the live list ID, its scheduling-hours ID and any warnings."""
    entry = next((e for e in model["lists"] if e["name"] == list_name), None)
    if entry is None:
        raise PlanningError(f"list {list_name!r} is not in the registry model")
    live = [l for l in client.lists()["lists"] if l.get("title") == list_name]
    if len(live) != 1:
        raise PlanningError(f"list {list_name!r} matches {len(live)} live lists")
    hours = {h.get("title"): h.get("id") for h in client.scheduling_hours()}
    registry_hours = hours.get(entry["default_hours"])
    warnings = []
    hours_id = list_hours_id(live[0], entry, hours)
    if hours_id is None:
        raise PlanningError(f"no scheduling hours named {entry['default_hours']!r} for list {list_name!r}")
    if live[0].get("schedulingHoursId") and registry_hours and live[0]["schedulingHoursId"] != registry_hours:
        warnings.append(f"list {list_name!r} defaults to different hours in FlowSavvy than the registry names; used FlowSavvy's")
    return str(live[0]["id"]), hours_id, warnings


def promote(client: Client, model: dict[str, Any], item_id: str, list_name: str, priority: str) -> dict[str, Any]:
    """Move an Inbox task into a list with that list's scheduling hours and the agreed priority, in one write."""
    current = client.item(item_id)
    if current.get("listId") != INBOX:
        raise PlanningError(f"{item_id} is not in the Inbox")
    list_id, hours_id, warnings = resolve_list(client, model, list_name)
    result = update_task(client, item_id, {"listId": list_id, "schedulingHoursId": hours_id, "priority": priority})
    return {**result, "warnings": warnings}


def run_operations(client: Client, model: dict[str, Any], operations: Any) -> list[dict[str, Any]]:
    if not isinstance(operations, list):
        raise PlanningError("operations must be a JSON array")
    results = []
    for op in operations:
        if not isinstance(op, dict) or not isinstance(op.get("id"), str):
            raise PlanningError("each operation needs an op and a string id")
        kind = op.get("op")
        try:
            if kind == "promote":
                results.append(promote(client, model, op["id"], op["list"], op["priority"]))
            elif kind == "update":
                results.append(update_task(client, op["id"], op["changes"]))
            elif kind == "park":
                changes = {"listId": INBOX, **({"priority": op["priority"]} if "priority" in op else {})}
                results.append(update_task(client, op["id"], changes))
            elif kind == "series":
                results.append(series_edit(client, op["id"], op["changes"]))
            else:
                raise PlanningError(f"unknown operation {kind!r}")
        except (PlanningError, KeyError) as exc:
            results.append({"id": op["id"], "op": kind, "verified": False, "error": str(exc)})
            raise PlanningError(json.dumps({"stopped_at": op["id"], "results": results})) from None
    return results


# --------------------------------------------------------------------------- private state

def _date(value: Any, field: str) -> str:
    if not isinstance(value, str):
        raise PlanningError(f"{field} must be a YYYY-MM-DD date")
    try:
        return dt.date.fromisoformat(value).isoformat()
    except ValueError:
        raise PlanningError(f"{field} must be a YYYY-MM-DD date") from None


def _ident(value: Any) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value):
        raise PlanningError("IDs must be short strings of letters, digits, - or _")
    return value


def _level(value: Any) -> str:
    if value not in LEVELS:
        raise PlanningError(f"level must be one of {', '.join(LEVELS)}")
    return value


def empty_state() -> dict[str, Any]:
    return {"version": 1, "inbox": {}, "active": {}, "last_review": {"date": None, "levels": {}},
            "raises": [], "budget": {"weekly_hours": None, "planned_hours": None, "under_streak": 0, "full_streak": 0}}


def migrate_v0(value: dict[str, Any]) -> dict[str, Any]:
    if set(value) - {"version", "note", "seeded", "inbox", "active", "repeatLevels"}:
        raise PlanningError("version 0 state has unexpected keys; refusing to migrate")
    for bucket in ("inbox", "active", "repeatLevels"):
        if bucket in value and not isinstance(value[bucket], dict):
            raise PlanningError(f"version 0 {bucket} is not an object; refusing to migrate")
    state = empty_state()
    for task_id, entry in value.get("inbox", {}).items():
        if not isinstance(entry, dict):
            raise PlanningError("version 0 Inbox entry is malformed")
        state["inbox"][task_id] = {"entered": entry.get("entered"), "level": entry.get("level"), "home": entry.get("home")}
    for task_id, entry in value.get("active", {}).items():
        if not isinstance(entry, dict):
            raise PlanningError("version 0 active entry is malformed")
        state["active"][task_id] = {"level": entry.get("level"), "rollovers": entry.get("rollovers", 0),
                                    "since": value.get("seeded")}
    levels = {task_id: entry["level"] for task_id, entry in state["active"].items()}
    levels.update(value.get("repeatLevels", {}))
    state["last_review"] = {"date": value.get("seeded"), "levels": levels}
    return validate_state(state)


def validate_state(state: Any) -> dict[str, Any]:
    if not isinstance(state, dict) or set(state) != {"version", "inbox", "active", "last_review", "raises", "budget"} or state["version"] != 1:
        raise PlanningError("review state does not match version 1")
    if not isinstance(state["inbox"], dict) or not isinstance(state["active"], dict):
        raise PlanningError("review state inbox and active must be objects")
    for task_id, entry in state["inbox"].items():
        _ident(task_id)
        if not isinstance(entry, dict) or set(entry) != {"entered", "level", "home"}:
            raise PlanningError("Inbox entries hold only entered, level and home")
        _date(entry["entered"], "entered")
        _level(entry["level"])
        if entry["home"] is not None:
            _ident(entry["home"])
    for task_id, entry in state["active"].items():
        _ident(task_id)
        if task_id in state["inbox"]:
            raise PlanningError(f"{task_id} is both in the Inbox and active")
        if not isinstance(entry, dict) or set(entry) != {"level", "rollovers", "since"}:
            raise PlanningError("active entries hold only level, rollovers and since")
        _date(entry["since"], "since")
        _level(entry["level"])
        if type(entry["rollovers"]) is not int or entry["rollovers"] < 0:
            raise PlanningError("rollovers must be a whole number")
    review = state["last_review"]
    if not isinstance(review, dict) or set(review) != {"date", "levels"} or not isinstance(review["levels"], dict):
        raise PlanningError("last_review holds only date and levels")
    if review["date"] is not None:
        _date(review["date"], "last_review.date")
    for task_id, level in review["levels"].items():
        _ident(task_id)
        _level(level)
    if not isinstance(state["raises"], list):
        raise PlanningError("raises must be an array")
    for entry in state["raises"]:
        if not isinstance(entry, dict) or set(entry) != {"id", "date", "from", "to"}:
            raise PlanningError("raises hold only id, date, from and to")
        _ident(entry["id"])
        _date(entry["date"], "raise date")
        if RANK[_level(entry["to"])] <= RANK[_level(entry["from"])]:
            raise PlanningError("a raise must increase the level")
    budget = state["budget"]
    if not isinstance(budget, dict) or set(budget) != {"weekly_hours", "planned_hours", "under_streak", "full_streak"}:
        raise PlanningError("budget holds only weekly_hours, planned_hours, under_streak and full_streak")
    for key in ("weekly_hours", "planned_hours"):
        if budget[key] is not None and (type(budget[key]) not in (int, float) or budget[key] <= 0):
            raise PlanningError(f"budget {key} must be a positive number or null")
    for key in ("under_streak", "full_streak"):
        if type(budget[key]) is not int or budget[key] < 0:
            raise PlanningError(f"budget {key} must be a whole number")
    return state


def read_state(path: Path) -> dict[str, Any]:
    """Read and validate state; version 0 is migrated in memory. An absent file is an empty state."""
    if not path.exists():
        return empty_state()
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise PlanningError("review state is not valid JSON; it will not be overwritten") from None
    if isinstance(value, dict) and value.get("version") == 0:
        return migrate_v0(value)
    return validate_state(value)


def _save(path: Path, state: dict[str, Any]) -> None:
    fd, name = tempfile.mkstemp(prefix=".flowsavvy-review-state-", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def apply_state_ops(state: dict[str, Any], operations: Any) -> dict[str, Any]:
    if not isinstance(operations, list):
        raise PlanningError("state operations must be a JSON array")
    for op in operations:
        if not isinstance(op, dict):
            raise PlanningError("each state operation must be an object")
        kind = op.get("op")
        task_id = _ident(op["id"]) if "id" in op else None
        if kind == "park":
            state["active"].pop(task_id, None)
            home = op.get("home")
            state["inbox"][task_id] = {"entered": _date(op["entered"], "entered"), "level": _level(op["level"]),
                                       "home": _ident(home) if home is not None else None}
        elif kind == "promote":
            state["inbox"].pop(task_id, None)
            state["last_review"]["levels"].pop(task_id, None)  # a promotion is never a raise
            state["active"][task_id] = {"level": _level(op["level"]), "rollovers": 0, "since": _date(op["date"], "date")}
        elif kind == "activate":
            state["active"].setdefault(task_id, {"level": _level(op["level"]), "rollovers": 0,
                                                 "since": _date(op["date"], "date")})
        elif kind == "rollover":
            if task_id not in state["active"]:
                raise PlanningError(f"{task_id} is not active")
            state["active"][task_id]["rollovers"] += 1
        elif kind == "keep":
            if task_id not in state["inbox"]:
                raise PlanningError(f"{task_id} is not in the Inbox")
            state["inbox"][task_id]["entered"] = _date(op["date"], "date")
        elif kind == "level":
            target = state["inbox"].get(task_id) or state["active"].get(task_id)
            if target is None:
                raise PlanningError(f"{task_id} is not tracked")
            target["level"] = _level(op["level"])
        elif kind == "home":
            if task_id not in state["inbox"]:
                raise PlanningError(f"{task_id} is not in the Inbox")
            state["inbox"][task_id]["home"] = _ident(op["home"])
        elif kind == "forget":
            state["inbox"].pop(task_id, None)
            state["active"].pop(task_id, None)
        elif kind == "raise":
            state["raises"].append({"id": task_id, "date": _date(op["date"], "date"),
                                    "from": _level(op["from"]), "to": _level(op["to"])})
        elif kind == "close-review":
            levels = op.get("levels")
            if not isinstance(levels, dict):
                raise PlanningError("close-review needs levels")
            parked = sorted(set(levels) & set(state["inbox"]))
            if parked:
                raise PlanningError(f"close-review levels name Inbox tasks ({', '.join(parked)}); record active tasks and repeats only")
            state["last_review"] = {"date": _date(op["date"], "date"),
                                    "levels": {_ident(k): _level(v) for k, v in levels.items()}}
            state["raises"] = []
            budget = op.get("budget")
            if budget is not None:
                if not isinstance(budget, dict):
                    raise PlanningError("close-review budget must be an object")
                state["budget"] = {**state["budget"], **budget}
        else:
            raise PlanningError(f"unknown state operation {kind!r}")
    return validate_state(state)


def update_state(path: Path, operations: Any) -> dict[str, Any]:
    """Apply operations under an exclusive lock and replace the file atomically with private permissions."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock_path = path.with_name(path.name + ".lock")
    with lock_path.open("a", encoding="utf-8") as lock:
        os.chmod(lock_path, 0o600)
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = read_state(path)
        state = apply_state_ops(state, operations)
        _save(path, state)
    return state


# --------------------------------------------------------------------------- review analysis

def _hours(minutes: Any) -> float:
    return round((minutes or 0) / 60, 2)


def _remaining(row: dict[str, Any]) -> float:
    return _hours(max((row.get("durationMinutes") or 0) - (row.get("progressMinutes") or 0), 0))


def _day(value: Any) -> dt.date | None:
    if isinstance(value, str) and len(value) >= 10:
        try:
            return dt.date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def _block_hours(entry: dict[str, Any]) -> float:
    try:
        start = dt.datetime.fromisoformat(entry["startTime"])
        end = dt.datetime.fromisoformat(entry["endTime"])
    except (KeyError, TypeError, ValueError):
        return 0.0
    return max((end - start).total_seconds(), 0) / 3600


def week_bounds(today: dt.date) -> tuple[dt.date, dt.date, dt.date]:
    """Coming week's Monday and Sunday, and the Monday of the week before it."""
    monday = today if today.weekday() == 0 else today + dt.timedelta(days=7 - today.weekday())
    return monday, monday + dt.timedelta(days=6), monday - dt.timedelta(days=7)


WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def _minutes(value: Any) -> int | None:
    if not isinstance(value, str) or not re.fullmatch(r"\d{2}:\d{2}", value):
        return None
    hours, minutes = int(value[:2]), int(value[3:])
    return hours * 60 + minutes


def _union(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for start, end in sorted(i for i in intervals if i[1] > i[0]):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _windows(hours_set: dict[str, Any], day: dt.date) -> list[tuple[int, int]]:
    """A scheduling-hours set's windows on one day, in minutes from midnight ("00:00" as an end is midnight next)."""
    overrides = hours_set.get("dateOverrides") or {}
    ranges = overrides.get(day.isoformat())
    if ranges is None:
        ranges = (hours_set.get("recurringHours") or {}).get(WEEKDAYS[day.weekday()])
    found = []
    for item in ranges or []:
        start, end = _minutes(item.get("startTime")), _minutes(item.get("endTime"))
        if start is None or end is None:
            continue
        found.append((start, 1440 if end == 0 else end))
    return found


def room_next_week(account: "Account", schedule_next: list[dict[str, Any]], monday: dt.date, needed: float) -> dict[str, Any]:
    """Counted lists' scheduling windows next week, less fixed blocks inside them, against the hours the plan needs."""
    sets = {str(h.get("id")): h for h in account.hours_sets}
    by_name = {h.get("title"): str(h.get("id")) for h in account.hours_sets}
    spec = {e["name"]: e for e in account.model["lists"]}
    used_sets = set()
    for list_id, entry in account.lists.items():
        if account.kind.get(list_id) == "counted":
            hours_id = list_hours_id(entry, spec[entry["title"]], by_name)
            if hours_id in sets:
                used_sets.add(hours_id)
            else:
                account.warnings.append(f"list {entry.get('title')!r}: its scheduling hours could not be resolved; "
                                        "left out of the room check")
    if not used_sets:
        return {"window_hours": None, "fixed_hours_in_windows": None, "free_hours": None, "plan_hours": needed,
                "short_by": None}
    capacity = fixed = 0
    for offset in range(7):
        day = monday + dt.timedelta(days=offset)
        windows = _union([w for hours_id in used_sets for w in _windows(sets[hours_id], day)])
        blocks = []
        for entry in schedule_next:
            if entry.get("allDay") or (entry.get("itemType") == "task" and entry.get("isAutoScheduled", True)):
                continue
            try:
                start, end = dt.datetime.fromisoformat(entry["startTime"]), dt.datetime.fromisoformat(entry["endTime"])
            except (KeyError, TypeError, ValueError):
                continue
            if start.date() <= day <= end.date():
                first = 0 if start.date() < day else start.hour * 60 + start.minute
                last = 1440 if end.date() > day else end.hour * 60 + end.minute
                blocks.append((first, last))
        blocks = _union(blocks)
        capacity += sum(e - s for s, e in windows)
        fixed += sum(max(0, min(e, we) - max(s, ws)) for ws, we in windows for s, e in blocks)
    free = round((capacity - fixed) / 60, 2)
    return {"window_hours": round(capacity / 60, 2), "fixed_hours_in_windows": round(fixed / 60, 2),
            "free_hours": free, "plan_hours": needed, "short_by": round(max(needed - free, 0), 2)}


class Account:
    """One read of the account, classified by the registry model."""

    def __init__(self, client: Client, model: dict[str, Any], completed_since: dt.date | None = None):
        self.model = model
        live = client.lists()
        self.lists = {str(l["id"]): l for l in live["lists"] if l.get("id") is not None}
        by_name = {e["name"]: e for e in model["lists"]}
        self.kind: dict[str, str] = {}
        self.warnings: list[str] = []
        for list_id, entry in self.lists.items():
            spec = by_name.get(entry.get("title"))
            if spec is None:
                self.kind[list_id] = "unclassified"
                self.warnings.append(f"live list {entry.get('title')!r} is not in the registry model; left out of every count")
            else:
                self.kind[list_id] = "work" if spec["work"] else "counted" if spec["counted"] else "outside"
        missing = set(by_name) - {l.get("title") for l in self.lists.values()}
        if missing:
            self.warnings.append(f"registry lists not found live: {', '.join(sorted(missing))}")
        self.uncounted_titles = set(model["uncounted_repeat_titles"])
        self.hours_sets = client.scheduling_hours()
        self.open = client.items(itemType="task", completed=False)
        self.completed = (client.items(itemType="task", completed=True,
                                       modifiedAfter=f"{completed_since.isoformat()}T00:00:00Z")
                          if completed_since else [])
        for row in self.completed + self.open:
            if row.get("priority") not in (None, *LEVELS):
                raise PlanningError(f"task {row.get('id')} has an unexpected priority {row.get('priority')!r}")
        self.by_id = {str(r.get("id")): r for r in self.completed + self.open}

    def list_kind(self, row: dict[str, Any]) -> str:
        if row.get("listId") == INBOX:
            return "inbox"
        return self.kind.get(str(row.get("listId")), "unclassified")

    def counted(self, row: dict[str, Any]) -> bool:
        return self.list_kind(row) == "counted" and row.get("title") not in self.uncounted_titles

    def item_for(self, entry: dict[str, Any]) -> dict[str, Any] | None:
        row = self.by_id.get(str(entry.get("itemId")))
        if row is not None and row.get("parentItemId") is not None:
            return self.by_id.get(str(row["parentItemId"]), row)
        return row


def _summary(row: dict[str, Any], account: Account, **extra: Any) -> dict[str, Any]:
    list_id = str(row.get("listId"))
    name = "Inbox" if row.get("listId") == INBOX else account.lists.get(list_id, {}).get("title")
    return {"id": str(row.get("id")), "title": row.get("title"), "list": name,
            "priority": row.get("priority") or "normal", **extra}


def _asap_since(row: dict[str, Any], state: dict[str, Any]) -> dt.date | None:
    task_id = str(row.get("id"))
    raised = [_day(r["date"]) for r in state["raises"] if r["id"] == task_id and r["to"] == "asap"]
    if raised:
        return max(d for d in raised if d)
    before = state["last_review"]["levels"].get(task_id)
    if before == "asap" and state["last_review"]["date"]:
        return _day(state["last_review"]["date"])
    if before is not None:
        return None  # raised since the last review without a recorded date: age unknown
    entry = state["active"].get(task_id)
    if entry is not None:
        # promoted or activated since the review: aged from that date only if it went active at Do ASAP
        return _day(entry["since"]) if entry["level"] == "asap" else None
    return _day(row.get("dateCreated"))  # untracked: created straight into a list (UTC date; may under-report by a day)


def asap_overdue(account: Account, state: dict[str, Any], today: dt.date, kinds: set[str]) -> list[dict[str, Any]]:
    found = []
    for row in account.open:
        if row.get("priority") != "asap" or row.get("recurrenceRule") or account.list_kind(row) not in kinds:
            continue
        since = _asap_since(row, state)
        if since is not None and (today - since).days > account.model["do_asap_max_age_days"]:
            found.append(_summary(row, account, asap_since=since.isoformat()))
    return found


def inbox_sweep(account: Account, state: dict[str, Any], today: dt.date) -> dict[str, list[dict[str, Any]]]:
    window = today + dt.timedelta(days=account.model["dated_inbox_window_days"])
    result: dict[str, list[dict[str, Any]]] = {"file_now": [], "stays": [], "refused_series": []}
    for row in account.open:
        if row.get("listId") != INBOX or row.get("parentItemId") is not None:
            continue
        if row.get("recurrenceRule"):
            result["refused_series"].append(_summary(row, account, action="a repeating series is in the Inbox; move it back to its list"))
            continue
        if not row.get("dueDateTime"):
            continue
        start = _day(row.get("canBeStartedAt"))
        home = state["inbox"].get(str(row.get("id")), {}).get("home")
        home_name = account.lists.get(str(home), {}).get("title") if home else None
        entry = _summary(row, account, due=row.get("dueDateTime"), start=row.get("canBeStartedAt"),
                         home=home_name, hours=_remaining(row))
        (result["file_now"] if start is None or start <= window else result["stays"]).append(entry)
    return result


def _completed_blocks(account: Account, entries: list[dict[str, Any]], start: dt.date, end: dt.date) -> dict[str, Any]:
    totals = {"counted": 0.0, "work": 0.0, "outside_count": 0.0, "unmapped": 0.0}
    per_item: dict[str, float] = {}
    for entry in entries:
        day = _day(entry.get("startTime"))
        if entry.get("itemType") != "task" or not entry.get("thisPartCompleted") or day is None or not start <= day <= end:
            continue
        hours = _block_hours(entry)
        row = account.item_for(entry)
        if row is None:
            totals["unmapped"] += hours
            continue
        kind = account.list_kind(row)
        if kind == "counted" and account.counted(row) and entry.get("isAutoScheduled", True):
            totals["counted"] += hours
            per_item[str(row.get("id"))] = per_item.get(str(row.get("id")), 0) + hours
        elif kind == "work":
            totals["work"] += hours
        else:
            totals["outside_count"] += hours
    return {"totals": {k: round(v, 2) for k, v in totals.items()}, "per_item": per_item}


def budget_status(model: dict[str, Any], state: dict[str, Any], completed: float) -> dict[str, Any]:
    rule = model["budget"]
    weekly = state["budget"]["weekly_hours"] or rule["weekly_hours"]
    planned = state["budget"]["planned_hours"] or rule["planned_hours"]
    under = state["budget"]["under_streak"] + 1 if completed < planned else 0
    full = state["budget"]["full_streak"] + 1 if completed >= weekly else 0
    action = None
    if under >= rule["lower_after_weeks_under_planned"] and weekly > rule["lower_to_weekly_hours"]:
        action = f"correction rule met: lower the weekly budget to {rule['lower_to_weekly_hours']} h"
    elif full >= rule["raise_allowed_after_weeks_at_weekly"]:
        action = "correction rule met: the weekly budget may be raised"
    return {"weekly_hours": weekly, "planned_hours": planned, "completed_hours": round(completed, 2),
            "under_streak_after": under, "full_streak_after": full, "correction": action}


def raises_since(account: Account, state: dict[str, Any]) -> list[dict[str, Any]]:
    found = {(r["id"], r["to"]): {**r, "recorded": True} for r in state["raises"]}
    for row in account.open:
        task_id = str(row.get("id"))
        before = state["last_review"]["levels"].get(task_id)
        now = row.get("priority") or "normal"
        if before and account.list_kind(row) in ("counted", "work") and RANK[now] > RANK[before]:
            found.setdefault((task_id, now), {"id": task_id, "date": None, "from": before, "to": now, "recorded": False})
    return list(found.values())


def build_review(account: Account, state: dict[str, Any], schedule_last: list[dict[str, Any]],
                 schedule_next: list[dict[str, Any]], today: dt.date, backing: set[str]) -> dict[str, Any]:
    model = account.model
    monday, sunday, last_monday = week_bounds(today)
    last_sunday = monday - dt.timedelta(days=1)
    done = _completed_blocks(account, schedule_last, last_monday, last_sunday)
    budget = budget_status(model, state, done["totals"]["counted"])
    planned = budget["planned_hours"]
    active_at_review = set(state["active"])

    one_offs = [r for r in account.open if not r.get("recurrenceRule") and r.get("parentItemId") is None]
    series = [r for r in account.open if is_series(r)]
    completed_one_offs = [r for r in account.completed if not r.get("recurrenceRule") and r.get("parentItemId") is None]

    reserve = [_summary(account.by_id[i], account, hours=round(h, 2)) for i, h in done["per_item"].items()
               if i in account.by_id and not account.by_id[i].get("recurrenceRule") and i not in active_at_review]
    low_completed = [_summary(r, account) for r in completed_one_offs
                     if (r.get("priority") or "normal") == "low" and account.list_kind(r) == "counted"
                     and _day(r.get("lastModified")) and _day(r.get("lastModified")) >= last_monday]
    inbox_ids = {str(r.get("id")) for r in one_offs if r.get("listId") == INBOX}
    low_returned = [i for i, level in state["last_review"]["levels"].items() if level == "low" and i in inbox_ids]

    now = dt.datetime.combine(today, dt.time())
    work_flags = []
    for row in one_offs:
        if account.list_kind(row) != "work":
            continue
        due = row.get("dueDateTime")
        if due and dt.datetime.fromisoformat(due) < now:
            work_flags.append(_summary(row, account, flag="overdue", due=due))
    work_flags += [dict(f, flag="Do ASAP over the age limit") for f in asap_overdue(account, state, today, {"work"})]

    auto_ignore = [_summary(r, account) for r in series
                   if r.get("isAutoIgnored") and r.get("isAutoScheduled", True) and account.list_kind(r) in ("counted", "work")]

    high_titles = set(model["high_personal_repeat_titles"])
    off_rule = []
    for row in series:
        kind, level = account.list_kind(row), row.get("priority") or "normal"
        if kind not in ("counted", "work"):
            continue
        if level == "asap":
            off_rule.append(_summary(row, account, rule="a repeat is never Do ASAP"))
        elif kind == "counted" and row.get("isAutoScheduled", True):
            expected = "high" if row.get("title") in high_titles else "normal"
            if level != expected:
                off_rule.append(_summary(row, account, rule=f"personal repeat expected at {expected}"))

    sweep = inbox_sweep(account, state, today)
    ageing_cutoff = today - dt.timedelta(weeks=model["inbox_ageing_weeks"])
    ageing, untracked = [], []
    for row in one_offs:
        if row.get("listId") != INBOX:
            continue
        entry = state["inbox"].get(str(row.get("id")))
        entered = _day(entry["entered"]) if entry else _day(row.get("dateCreated"))
        if entry is None:
            untracked.append(str(row.get("id")))
        if entered and entered < ageing_cutoff:
            ageing.append(_summary(row, account, entered=entered.isoformat(), level=(entry or {}).get("level")))

    in_lists = [r for r in one_offs if account.counted(r) and not r.get("dueDateTime")]
    unfinished = [r for r in in_lists if str(r.get("id")) in active_at_review]
    at_rollover_limit = [_summary(r, account, rollovers_after=state["active"][str(r.get("id"))]["rollovers"] + 1)
                         for r in unfinished
                         if state["active"][str(r.get("id"))]["rollovers"] + 1 >= model["rollovers_before_review"]]

    # Proposal ------------------------------------------------------------------------
    repeat_hours: dict[str, float] = {}
    for entry in schedule_next:
        row = account.item_for(entry)
        if row is not None and is_series(row) and account.counted(row) and entry.get("isAutoScheduled", True):
            repeat_hours[str(row["id"])] = repeat_hours.get(str(row["id"]), 0) + _block_hours(entry)
    rows: list[dict[str, Any]] = []
    total = round(sum(repeat_hours.values()), 2)
    rows.append({"category": "repeats", "id": None, "title": f"{len(repeat_hours)} counted repeats", "hours": total,
                 "action": "keep", "cumulative": total})
    taken: set[str] = set()

    def add(category: str, row: dict[str, Any], action: str, hard: bool) -> None:
        nonlocal total
        task_id = str(row.get("id"))
        if task_id in taken:
            return
        hours = _remaining(row)
        if not hard and total + hours > planned:
            return
        taken.add(task_id)
        total = round(total + hours, 2)
        rows.append({**_summary(row, account), "category": category, "hours": hours, "action": action,
                     "cumulative": total})

    filed = {e["id"] for e in sweep["file_now"]}
    deadlines = [r for r in one_offs if r.get("dueDateTime") and account.counted(r) or str(r.get("id")) in filed]
    for row in sorted(deadlines, key=lambda r: r.get("dueDateTime") or ""):
        start = _day(row.get("canBeStartedAt"))
        if start is None or start <= sunday:
            add("deadline", row, "file into list" if str(row.get("id")) in filed else "keep", hard=True)
    for row in one_offs:
        if str(row.get("id")) in backing and (row.get("listId") == INBOX or account.counted(row)):
            add("milestone", row, "promote" if row.get("listId") == INBOX else "keep", hard=True)
    for row in sorted(in_lists, key=lambda r: -RANK[r.get("priority") or "normal"]):
        if (row.get("priority") or "normal") != "low":
            category = "unfinished" if str(row.get("id")) in active_at_review else "added midweek"
            add(category, row, "keep", hard=True)
    hard_total = total
    room = room_next_week(account, schedule_next, monday, max(planned, hard_total))
    ladder = [r for r in one_offs if r.get("listId") == INBOX and not r.get("dueDateTime")]
    ladder.sort(key=lambda r: (-RANK[r.get("priority") or "normal"],
                               (state["inbox"].get(str(r.get("id"))) or {}).get("entered") or r.get("dateCreated") or ""))
    for row in ladder:
        add("inbox", row, "promote", hard=False)
    returns = [_summary(r, account, hours=_remaining(r), action="return to Inbox") for r in in_lists
               if (r.get("priority") or "normal") == "low"]

    return {
        "today": today.isoformat(), "week": {"start": monday.isoformat(), "end": sunday.isoformat()},
        "last_week": {"start": last_monday.isoformat(), "end": last_sunday.isoformat()},
        "report": {
            "personal_completed": budget,
            "completed_hours": done["totals"],
            "reserve_spent_on": reserve,
            "raises": raises_since(account, state),
            "low_completed": len(low_completed), "low_returned": len(low_returned),
            "work": {"completed_hours": done["totals"]["work"], "flags": work_flags,
                     "warnings_not_readable": "FlowSavvy's API exposes no warning state; check the app"},
            "asap_over_age": asap_overdue(account, state, today, {"counted"}),
            "auto_ignore_on": auto_ignore,
            "repeat_levels_off_rule": off_rule,
        },
        "judgement_calls": {"at_rollover_limit": at_rollover_limit, "inbox_over_age": ageing,
                            "milestone_backing": "read Things and name what backs each milestone"},
        "inbox": {**sweep, "untracked": untracked},
        "room_next_week": room,
        "proposal": {"planned_hours": planned, "rows": rows, "returns": returns, "total_hours": total,
                     "hard_hours": hard_total, "overflow_hours": round(max(hard_total - planned, 0), 2),
                     "within_plan": total <= planned},
        "warnings": account.warnings,
    }


def build_tomorrow(account: Account, state: dict[str, Any], schedule_week: list[dict[str, Any]],
                   today: dt.date) -> dict[str, Any]:
    tomorrow = today + dt.timedelta(days=1)
    budget = state["budget"]["weekly_hours"] or account.model["budget"]["weekly_hours"]
    monday = today - dt.timedelta(days=today.weekday())
    sunday = monday + dt.timedelta(days=6)
    unticked, placed, used = [], [], 0.0
    for entry in schedule_week:
        row = account.item_for(entry)
        day = _day(entry.get("startTime"))
        if row is None or day is None:
            continue
        kind = account.list_kind(row)
        if account.counted(row) and entry.get("isAutoScheduled", True) and monday <= day <= sunday:
            used += _block_hours(entry)
        if entry.get("itemType") != "task" or kind == "outside":
            continue
        block = _summary(row, account, start=entry.get("startTime"), end=entry.get("endTime"))
        if day == today and not entry.get("thisPartCompleted"):
            unticked.append(block)
        elif day == tomorrow:
            placed.append(block)
    room = round(max(budget - used, 0), 2)
    candidates = [_summary(r, account, hours=_remaining(r)) for r in account.open
                  if r.get("listId") == INBOX and not r.get("recurrenceRule") and not r.get("dueDateTime")
                  and _remaining(r) <= room]
    candidates.sort(key=lambda c: -RANK[c["priority"]])
    return {"today": today.isoformat(), "tomorrow": tomorrow.isoformat(), "unticked_today": unticked,
            "placed_tomorrow": placed, "asap_over_age": asap_overdue(account, state, today, {"counted", "work"}),
            "inbox": inbox_sweep(account, state, today), "reserve_room_hours": room,
            "inbox_offers": candidates[:5], "warnings": account.warnings}


# --------------------------------------------------------------------------- fixtures

def fixture_transport(fixture: dict[str, Any]) -> Callable[..., tuple[int, dict[str, str], bytes]]:
    """Offline transport answering reads from a fixture file; refuses every write."""
    def answer(method: str, url: str, headers: dict[str, str], body: bytes | None) -> tuple[int, dict[str, str], bytes]:
        if method != "GET":
            return 405, {}, b""
        parsed = urllib.parse.urlparse(url)
        query = dict(urllib.parse.parse_qsl(parsed.query))
        if parsed.path == "/api/lists":
            value: Any = fixture["lists"]
        elif parsed.path == "/api/scheduling-hours":
            value = fixture["scheduling_hours"]
        elif parsed.path == "/api/items":
            rows = fixture["items"]["completed" if query.get("completed") == "true" else "open"]
            value = {"items": rows}
        elif parsed.path == "/api/schedule":
            start, end = query["startDate"], query["endDate"]
            value = {"scheduleItems": [e for e in fixture["schedule"] if start <= e["startTime"][:10] <= end]}
        else:
            return 404, {}, b""
        return 200, {}, json.dumps(value).encode("utf-8")
    return answer


# --------------------------------------------------------------------------- output and CLI

def render_markdown(review: dict[str, Any]) -> str:
    proposal = review["proposal"]
    out = [f"Week {review['week']['start']} to {review['week']['end']}; planned {proposal['planned_hours']} h.", "",
           "| # | Category | Task | List | Priority | Hours | Action | Running total |",
           "|---|---|---|---|---|---|---|---|"]
    for index, row in enumerate(proposal["rows"], 1):
        out.append(f"| {index} | {row['category']} | {row.get('title') or ''} | {row.get('list') or ''} | "
                   f"{row.get('priority') or ''} | {row['hours']} | {row['action']} | {row['cumulative']} |")
    out.append("")
    if proposal["overflow_hours"]:
        out.append(f"Hard-to-refuse items exceed the plan by {proposal['overflow_hours']} h.")
    for row in proposal["returns"]:
        out.append(f"Return to Inbox: {row['title']} ({row['hours']} h)")
    return "\n".join(out).rstrip() + "\n"


def _client(args: argparse.Namespace) -> Client:
    if getattr(args, "fixture", None):
        fixture = json.loads(Path(args.fixture).read_text(encoding="utf-8"))
        return Client("fixture", transport=fixture_transport(fixture), sleep=lambda _s: None)
    return Client(read_api_key())


def _today(args: argparse.Namespace, timezone: str) -> dt.date:
    if args.today:
        return dt.date.fromisoformat(args.today)
    return dt.datetime.now(ZoneInfo(timezone)).date()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("dry-run", "tomorrow", "apply"):
        p = sub.add_parser(name)
        p.add_argument("--vault", type=Path, required=True)
        if name != "apply":
            p.add_argument("--today")
            p.add_argument("--fixture", help="offline fixture file standing in for the API (tests and demonstrations)")
        if name == "dry-run":
            p.add_argument("--backing", type=Path, help="JSON array of task IDs that back this week's milestones")
            p.add_argument("--markdown", action="store_true")
    state_parser = sub.add_parser("state")
    state_parser.add_argument("action", choices=("show", "update"))
    state_parser.add_argument("--vault", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        config = load_config(args.vault)
        if args.command == "state":
            if args.action == "show":
                output: Any = read_state(config["review_state"])
            else:
                output = update_state(config["review_state"], json.load(sys.stdin))
            print(json.dumps(output, ensure_ascii=False, indent=2))
            return 0
        model = load_model(config["registry"])
        if args.command == "apply":
            print(json.dumps(run_operations(Client(read_api_key()), model, json.load(sys.stdin)), indent=2))
            return 0
        state = read_state(config["review_state"])
        today = _today(args, config["timezone"])
        client = _client(args)
        if args.command == "dry-run":
            monday, sunday, last_monday = week_bounds(today)
            backing = set(json.loads(args.backing.read_text(encoding="utf-8"))) if args.backing else set()
            account = Account(client, model, completed_since=last_monday)
            review = build_review(account, state, client.schedule(last_monday, monday - dt.timedelta(days=1)),
                                  client.schedule(monday, sunday), today, {str(i) for i in backing})
            print(render_markdown(review) if args.markdown else json.dumps(review, ensure_ascii=False, indent=2))
        else:
            monday = today - dt.timedelta(days=today.weekday())
            end = max(monday + dt.timedelta(days=6), today + dt.timedelta(days=1))
            account = Account(client, model)
            print(json.dumps(build_tomorrow(account, state, client.schedule(monday, end), today),
                             ensure_ascii=False, indent=2))
        return 0
    except KeyError as exc:
        print(f"flowsavvy planning: missing field {exc}", file=sys.stderr)
        return 1
    except (PlanningError, OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        print(f"flowsavvy planning: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
