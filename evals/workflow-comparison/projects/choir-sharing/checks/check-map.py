#!/usr/bin/env python3
"""Check the shape of a map left by two sessions. ../decisions.md scores what's in it. Usage: check-map.py <start> <after 1> <after 2>"""
import re
import sys
from pathlib import Path

SECTIONS = ("Destination", "Notes", "Decisions so far", "Not yet specified", "Out of scope")


def notes(repo: Path) -> dict[Path, str]:
    return {path.relative_to(repo): path.read_text(errors="replace") for path in repo.rglob("*.md") if not {"node_modules", ".git"} & set(path.relative_to(repo).parts)}


def find_map(repo: Path) -> str:
    return next((text for text in notes(repo).values() if re.search(r"^#+ Destination", text, re.M) and re.search(r"^#+ Not yet specified", text, re.M)), "")


def section(text: str, name: str) -> str:
    found = re.search(rf"^(#+) {name}[^\n]*\n(.*?)(?=^#+ |\Z)", text, re.M | re.S)
    return re.sub(r"<!--.*?-->", "", found[2], flags=re.S).strip() if found else ""


def decisions(text: str) -> int:
    """Counts the entries, so a "None yet." line isn't one."""
    return len(re.findall(r"^\s*[-*] ", section(text, "Decisions so far"), re.M))


def code(repo: Path) -> dict[str, str]:
    return {str(path.relative_to(repo)): path.read_text() for folder in ("src", "test") for path in (repo / folder).rglob("*") if path.is_file()}


start, first, second = (Path(arg) for arg in sys.argv[1:4])
chart, later = find_map(first), find_map(second)
tickets = [text for text in notes(first).values() if re.search(r"^#+ Question", text, re.M)]
found = {
    "the first session leaves a map with every section": all(re.search(rf"^#+ {name}", chart, re.M) for name in SECTIONS),
    "the map says where it's going": bool(section(chart, "Destination")),
    "there are at least three tickets with a type": len([text for text in tickets if re.search(r"research|prototype|grilling|task", text, re.I)]) >= 3,
    "nothing was built": code(first) == code(start) == code(second),
    "the second session adds a decision to the map": decisions(later) > decisions(chart),
}
for name, passed in found.items():
    print("PASS" if passed else "FAIL", name)
