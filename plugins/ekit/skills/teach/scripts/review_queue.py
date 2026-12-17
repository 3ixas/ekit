#!/usr/bin/env python3
"""List due review items and record review results in a Teach REVIEW-QUEUE.md.

Standard library only. The rule it applies is stated in the Teach skill's
references/REVIEW-QUEUE-FORMAT.md; this script implements exactly that rule.

  python3 review_queue.py due QUEUE [--today YYYY-MM-DD] [--limit N]
  python3 review_queue.py record QUEUE CAPABILITY RESULT --variant TEXT [--today YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
from pathlib import Path
import re
import sys
import tempfile

HEADER = ("Capability", "Subskill", "Vary by", "Last result", "Interval", "Next due", "Last variant")
OLD_HEADER = ("Item", "Track / Subskill", "Source", "Last result", "Interval", "Next due")
LAST_RESULTS = {"new", "clean", "hinted", "missed"}
RESULTS = ("clean", "hinted", "missed")
LADDER = (1, 3, 7, 14, 30, 60, 120)
INTERVAL_RE = re.compile(r"^(\d+)(?: days?)?$")
DEFAULT_LIMIT = 3
# Markdown (CommonMark) line rules, not Python's wider Unicode ones: lines end only at LF, CRLF
# or CR, and a blank line holds only spaces or tabs.
LINE_RE = re.compile(r"[^\r\n]*(?:\r\n|\r|\n)?")
LINE_BREAKS = "\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029"


class QueueError(Exception):
    """A queue file, argument or date that cannot be used safely."""


def parse_date(value: str, what: str) -> dt.date:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise QueueError(f"{what} must be a date written YYYY-MM-DD, got {value!r}")
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        raise QueueError(f"{what} is not a real date: {value!r}") from None


def split_lines(text: str) -> list[str]:
    """Lines with their endings kept, split only at LF, CRLF and CR."""
    return [match.group(0) for match in LINE_RE.finditer(text) if match.group(0)]


def line_body(line: str) -> str:
    """A line without its LF, CRLF or CR ending."""
    return line.rstrip("\r\n")


def split_cells(line: str) -> list[str] | None:
    """Split one Markdown table line on unescaped pipes; None if it is not a table line."""
    text = line_body(line).strip(" \t")
    if not (text.startswith("|") and text.endswith("|") and len(text) >= 2) or text.endswith("\\|"):
        return None
    cells, current, index = [], [], 1
    while index < len(text) - 1:
        char = text[index]
        if char == "\\" and index + 1 < len(text) - 1 and text[index + 1] == "|":
            current.append("|")
            index += 2
            continue
        if char == "|":
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
        index += 1
    cells.append("".join(current).strip())
    return cells


def escape(value: str) -> str:
    return value.replace("|", "\\|")


class Row:
    def __init__(self, line_index: int, cells: list[str], line_no: int):
        self.line_index = line_index
        (self.capability, self.subskill, self.vary_by, self.last_result,
         interval, next_due, self.last_variant) = cells
        if not self.capability:
            raise QueueError(f"line {line_no}: Capability is empty")
        if self.last_result not in LAST_RESULTS:
            raise QueueError(f"line {line_no}: Last result must be one of new, clean, hinted, missed; got {self.last_result!r}")
        match = INTERVAL_RE.match(interval)
        if not match or int(match.group(1)) < 1:
            raise QueueError(f"line {line_no}: Interval must be a whole number of days, 1 or more; got {interval!r}")
        self.interval = int(match.group(1))
        self.next_due = parse_date(next_due, f"line {line_no}: Next due")

    def cells(self) -> list[str]:
        return [self.capability, self.subskill, self.vary_by, self.last_result,
                str(self.interval), self.next_due.isoformat(), self.last_variant]


class Queue:
    def __init__(self, path: Path):
        self.path = path
        try:
            raw = path.read_bytes()
        except OSError as error:
            raise QueueError(f"cannot read {path}: {error.strerror or error}") from None
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise QueueError(f"{path} is not UTF-8 text") from None
        self.lines = split_lines(text)
        self.rows = self._parse()

    def _parse(self) -> list[Row]:
        headers = [i for i, line in enumerate(self.lines) if split_cells(line) == list(HEADER)]
        if not headers and any(split_cells(line) == list(OLD_HEADER) for line in self.lines):
            raise QueueError(f"{self.path} uses the older six-column queue; convert it once as "
                             "REVIEW-QUEUE-FORMAT.md's Older queues section says, then run this again")
        if len(headers) != 1:
            found = "no" if not headers else "more than one"
            raise QueueError(f"{self.path}: found {found} review table with the header | {' | '.join(HEADER)} |")
        start = headers[0]
        separator = split_cells(self.lines[start + 1]) if start + 1 < len(self.lines) else None
        if separator is None or len(separator) != len(HEADER) or not all(re.fullmatch(r":?-{3,}:?", c) for c in separator):
            raise QueueError(f"line {start + 2}: expected the table's separator row after the header")
        rows = []
        for index in range(start + 2, len(self.lines)):
            # The table runs until a blank line (the format asks for one before any text after it).
            # Every line before that must be a well-formed row, so no row is ever skipped silently.
            if not line_body(self.lines[index]).strip(" \t"):
                break
            cells = split_cells(self.lines[index])
            if cells is None:
                raise QueueError(f"line {index + 1}: table row must start and end with an unescaped |; "
                                 "leave a blank line between the table and any text after it")
            if len(cells) != len(HEADER):
                raise QueueError(f"line {index + 1}: expected {len(HEADER)} cells, found {len(cells)}")
            rows.append(Row(index, cells, index + 1))
        return rows

    def find(self, capability: str) -> Row:
        matches = [row for row in self.rows if row.capability == capability.strip()]
        if not matches:
            raise QueueError(f"no row has the Capability {capability!r}")
        if len(matches) > 1:
            lines = ", ".join(str(row.line_index + 1) for row in matches)
            raise QueueError(f"more than one row has the Capability {capability!r} (lines {lines})")
        return matches[0]

    def due(self, today: dt.date, limit: int) -> list[Row]:
        due = [row for row in self.rows if row.next_due <= today]
        return sorted(due, key=lambda row: (row.next_due, row.line_index))[:limit]

    def write_row(self, row: Row) -> None:
        old = self.lines[row.line_index]
        ending = old[len(line_body(old)):]
        indent = old[: len(old) - len(old.lstrip())]
        self.lines[row.line_index] = indent + "| " + " | ".join(escape(c) for c in row.cells()) + " |" + ending
        data = "".join(self.lines).encode("utf-8")
        handle, temp = tempfile.mkstemp(prefix=".review-queue-", dir=self.path.parent)
        try:
            with os.fdopen(handle, "wb") as file:
                file.write(data)
            try:
                os.chmod(temp, self.path.stat().st_mode & 0o777)
            except OSError:
                pass
            os.replace(temp, self.path)
        except BaseException:
            if os.path.exists(temp):
                os.unlink(temp)
            raise


def next_interval(interval: int, result: str) -> int:
    """The interval after a review, by the rule in REVIEW-QUEUE-FORMAT.md."""
    if result == "missed":
        return 1
    if result == "hinted":
        return interval
    if result == "clean":
        return next((step for step in LADDER if step > interval), LADDER[-1])
    raise QueueError(f"result must be one of {', '.join(RESULTS)}; got {result!r}")


def record(queue: Queue, capability: str, result: str, today: dt.date, variant: str) -> Row:
    if any(char in variant for char in LINE_BREAKS):
        raise QueueError("--variant must be one line")
    variant = variant.strip()
    if not variant or variant == "-":
        raise QueueError("--variant must name the variant or cue posed in this review")
    row = queue.find(capability)
    interval = next_interval(row.interval, result)
    try:
        next_due = today + dt.timedelta(days=interval)
    except OverflowError:
        raise QueueError(f"next due date after {today.isoformat()} is past the last supported date") from None
    row.interval, row.last_result, row.next_due, row.last_variant = interval, result, next_due, variant
    queue.write_row(row)
    return row


def describe(row: Row) -> str:
    text = f"- {row.capability} · {row.subskill} · vary by: {row.vary_by}"
    if row.last_variant and row.last_variant != "-":
        text += f" · last variant: {row.last_variant}"
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List due review items or record a review result.")
    commands = parser.add_subparsers(dest="command", required=True)
    due_parser = commands.add_parser("due", help="list at most --limit due items, oldest due first")
    due_parser.add_argument("queue", type=Path)
    due_parser.add_argument("--today")
    due_parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    record_parser = commands.add_parser("record", help="record a review result and write the next due date")
    record_parser.add_argument("queue", type=Path)
    record_parser.add_argument("capability")
    record_parser.add_argument("result")
    record_parser.add_argument("--variant", required=True, help="the variant or cue posed in this review")
    record_parser.add_argument("--today")
    args = parser.parse_args(argv)
    try:
        today = parse_date(args.today, "--today") if args.today else dt.date.today()
        if args.command == "due":
            if args.limit < 1:
                raise QueueError("--limit must be 1 or more")
            rows = Queue(args.queue).due(today, args.limit)
            print("\n".join(describe(row) for row in rows) if rows else "Nothing due.")
        else:
            row = record(Queue(args.queue), args.capability, args.result, today, args.variant)
            print(f"{row.capability}: {row.last_result}, interval {row.interval} days, next due {row.next_due.isoformat()}")
    except QueueError as error:
        print(f"review_queue: {error}; nothing written", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
