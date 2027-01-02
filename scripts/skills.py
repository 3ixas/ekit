#!/usr/bin/env python3
"""Validate, install, update-check, and diagnose Elias's owned skills."""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import date, datetime, timezone
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Sequence
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("software-workflows", "engineering-specialists", "frontend-and-design", "research-and-decisions", "writing-and-artifacts", "agent-system")
LIFECYCLES = ("skills", "candidates", "paused")
INVOCATIONS = {"automatic", "supporting", "explicit"}
ROLES = {"lead", "engineer", "principal", "either"}
ORIGINS = {"original", "imported", "adapted", "synthesized"}
SOURCE_USES = {"copied", "adapted", "informed-by"}
CAPABILITY_STATUSES = {"available", "missing", "unverified", "unsupported", "conditional"}
SKILL_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DIGEST_RE = re.compile(r"^(?:sha256|git-(?:commit|tree|blob)|version):[^\s]+$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\n]+)\)")
SECRET_PATTERNS = (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), re.compile(r"\bAKIA[0-9A-Z]{16}\b"), re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"))
RUNTIME_ENTRIES = {"SKILL.md", "README.md", "agents", "references", "scripts", "assets", "LICENSE.txt", "NOTICE.txt"}
BUNDLE_ENTRIES = RUNTIME_ENTRIES | {"metadata.json", "evals"}
MARKER = ".elias-agent-skills.json"
CLAUDE_PLUGIN_DIR = Path("plugins/ekit")
MARKER_SCHEMA = 1
OPENCODE_FILE_MARKER = re.compile(rb"^<!-- elias-agent-skills opencode managed v1 sha256:([0-9a-f]{64}) -->\n")
ANTIGRAVITY_FILE_MARKER = re.compile(rb"^<!-- ekit antigravity managed v1 sha256:([0-9a-f]{64}) -->\n")
ANTIGRAVITY_RULE_BYTES = 24_000
# Sections of config/AGENTS.md that only Claude threads use.
ANTIGRAVITY_OMITTED_SECTIONS = ("Claude Code",)
WORKFLOW_PATHS_FILE = Path("config/paths.json")
README_PATHS_START = "<!-- ekit workflow-paths:start -->"
README_PATHS_END = "<!-- ekit workflow-paths:end -->"
WORKFLOWS_BUNDLE = Path("skills/agent-system/workflows")
SKILL_CATALOGUE_FILE = WORKFLOWS_BUNDLE / "references" / "skill-catalogue.md"
BUDGET_FILE = Path("config/budget.json")
# Measured in saved Claude sessions, 28 December 2026: about 2.95 characters to a token.
CHARACTERS_PER_TOKEN = 2.95


class CheckError(ValueError):
    """A user-correctable repository or runtime integrity error."""


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CheckError(f"{path}: {exc}") from exc


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def files_under(root: Path) -> Iterable[Path]:
    ignored = {".git", "__pycache__", ".pytest_cache", ".DS_Store"}
    if not root.exists():
        return
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            continue
        if path.is_file() and not any(part in ignored for part in path.relative_to(root).parts):
            yield path


def bytes_hash(content: bytes) -> str:
    return "sha256:" + hashlib.sha256(content).hexdigest()


def file_hash(path: Path) -> str:
    return bytes_hash(path.read_bytes())


def frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise CheckError(f"{path}: missing frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise CheckError(f"{path}: unclosed frontmatter") from exc
    result: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise CheckError(f"{path}: unsupported frontmatter line {line!r}")
        key = key.strip()
        if key in result:
            raise CheckError(f"{path}: duplicate frontmatter key {key}")
        result[key] = value.strip().strip('"').strip("'")
    return result


def discover(root: Path) -> list[dict[str, Any]]:
    bundles: list[dict[str, Any]] = []
    for lifecycle in LIFECYCLES:
        lifecycle_root = root / lifecycle
        if not lifecycle_root.is_dir():
            continue
        for group_dir in sorted(p for p in lifecycle_root.iterdir() if p.is_dir()):
            if group_dir.name not in GROUPS:
                continue
            for bundle in sorted(p for p in group_dir.iterdir() if p.is_dir()):
                bundles.append({"lifecycle": lifecycle, "group": group_dir.name, "id": bundle.name, "path": bundle})
    return bundles


def _safe_relative_source_path(value: Any) -> bool:
    if not isinstance(value, str) or not value or "\\" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts and "." not in path.parts


BACKTICK_REFERENCE_RE = re.compile(r"`((?:\./)?references/[^`\s]+\.md)`")


def _unlinked_reference_errors(bundle: Path) -> list[str]:
    """Every reference Markdown file must be reachable from SKILL.md through links or backticked paths."""
    references = bundle / "references"
    if not references.is_dir():
        return []
    expected = {path.resolve() for path in references.rglob("*.md") if not path.is_symlink()}
    skill = (bundle / "SKILL.md").resolve()
    seen: set[Path] = set()
    pending = [skill]
    while pending:
        current = pending.pop()
        if current in seen or not current.is_file():
            continue
        seen.add(current)
        text = current.read_text(encoding="utf-8", errors="replace")
        for raw in LINK_RE.findall(text):
            target = raw.strip().strip("<>").split("#", 1)[0]
            if target and not urlparse(target).scheme and target.endswith(".md"):
                pending.append((current.parent / target).resolve())
        for target in BACKTICK_REFERENCE_RE.findall(text):
            for base in (current.parent, bundle):
                candidate = (base / target).resolve()
                if candidate.is_file():
                    pending.append(candidate)
    return [f"{path}: reference is not linked from SKILL.md or a linked reference" for path in sorted(expected - seen)]


NAMED_PATH_RE = re.compile(r"(?<![\w/.-])((?:\./)?(?:references|scripts|assets)/[\w./-]+\.\w+)")
OTHER_SKILL_PREFIX_RE = re.compile(r"skill's\s+`?$")


def _visible_markdown(markdown: Path) -> str:
    """Return the Markdown text outside fenced code blocks."""
    visible: list[str] = []
    fence: str | None = None
    for line in markdown.read_text(encoding="utf-8").splitlines():
        stripped = line.lstrip()
        if fence is None and (stripped.startswith("```") or stripped.startswith("~~~")):
            fence = stripped[:3]
            continue
        if fence is not None and stripped.startswith(fence):
            fence = None
            continue
        if fence is None:
            visible.append(line)
    return "\n".join(visible)


def _missing_named_path_errors(bundle: Path) -> list[str]:
    """A bundle path named in prose or backticks must exist, unless it is attributed to another skill."""
    errors: list[str] = []
    snapshots = bundle / "references" / "source-methods"
    files = [bundle / "SKILL.md", *sorted((bundle / "references").rglob("*.md"))]
    for markdown in files:
        if not markdown.is_file() or markdown.is_symlink() or snapshots in markdown.parents:
            continue
        text = _visible_markdown(markdown)
        for match in NAMED_PATH_RE.finditer(text):
            if OTHER_SKILL_PREFIX_RE.search(text[max(0, match.start() - 40):match.start()]):
                continue
            target = match.group(1)
            if not any((base / target).exists() for base in (markdown.parent, bundle)):
                errors.append(f"{markdown}: names missing bundle file: {target}")
    return sorted(set(errors))


def _markdown_errors(bundle: Path) -> list[str]:
    errors: list[str] = []
    for markdown in bundle.rglob("*.md"):
        if markdown.is_symlink():
            continue
        for raw in LINK_RE.findall(_visible_markdown(markdown)):
            target = raw.strip().strip("<>").split("#", 1)[0]
            if not target or urlparse(target).scheme in {"http", "https", "mailto"}:
                continue
            candidate = (markdown.parent / target).resolve()
            try:
                candidate.relative_to(bundle.resolve())
            except ValueError:
                errors.append(f"{markdown}: link escapes its skill bundle: {raw}")
                continue
            if not candidate.exists():
                errors.append(f"{markdown}: missing linked file: {raw}")
    return errors


def _metadata_errors(root: Path, item: dict[str, Any], tools: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    bundle: Path = item["path"]
    skill_id = item["id"]
    skill_path = bundle / "SKILL.md"
    metadata_path = bundle / "metadata.json"
    if not skill_path.is_file():
        return [f"{bundle}: SKILL.md is required"], []
    try:
        fm = frontmatter(skill_path)
    except (CheckError, UnicodeDecodeError) as exc:
        errors.append(str(exc))
        fm = {}
    if fm.get("name") != skill_id:
        errors.append(f"{skill_path}: frontmatter name must equal {skill_id}")
    if not fm.get("description"):
        errors.append(f"{skill_path}: description is required")
    try:
        metadata = read_json(metadata_path)
    except CheckError as exc:
        return errors + [str(exc)], []
    if not isinstance(metadata, dict):
        return errors + [f"{metadata_path}: must contain an object"], []
    for key, expected in (("id", skill_id), ("group", item["group"])):
        if metadata.get(key) != expected:
            errors.append(f"{metadata_path}: {key} must equal {expected}")
    origin = metadata.get("origin")
    if origin not in ORIGINS:
        errors.append(f"{metadata_path}: invalid origin")
    invocation = metadata.get("invocation")
    if not isinstance(invocation, list) or not invocation or not all(isinstance(v, str) for v in invocation):
        errors.append(f"{metadata_path}: invocation must be a non-empty string list")
        invocation_values: list[str] = []
    else:
        invocation_values = invocation
        if len(set(invocation_values)) != len(invocation_values) or not set(invocation_values) <= INVOCATIONS:
            errors.append(f"{metadata_path}: invalid or duplicate invocation")
    role = metadata.get("role")
    if not isinstance(role, str) or role not in ROLES:
        errors.append(f"{metadata_path}: role must be one of {', '.join(sorted(ROLES))}")
    if "authority_stop" in metadata and not _nonempty_single_line(metadata["authority_stop"]):
        errors.append(f"{metadata_path}: authority_stop must be a non-empty single-line string")
    if "explicit" in invocation_values and item["lifecycle"] == "skills":
        if fm.get("disable-model-invocation") == "true":
            errors.append(f"{bundle}: user-requested skill must remain model-loadable")
        policy_path = bundle / "agents" / "openai.yaml"
        if not policy_path.is_file() or "allow_implicit_invocation: true" not in policy_path.read_text(encoding="utf-8"):
            errors.append(f"{bundle}: user-requested skill requires model-loadable agents/openai.yaml policy")
    sources = metadata.get("sources")
    if not isinstance(sources, list):
        errors.append(f"{metadata_path}: sources must be a list")
        sources = []
    if origin != "original" and not sources:
        errors.append(f"{metadata_path}: non-original skill requires at least one source")
    for index, source in enumerate(sources):
        label = f"{metadata_path}: source {index + 1}"
        if not isinstance(source, dict):
            errors.append(f"{label} must be an object")
            continue
        required = {"repository", "ref", "path", "digest", "license", "use", "changes"}
        missing = sorted(required - set(source))
        if missing:
            errors.append(f"{label} missing {', '.join(missing)}")
            continue
        if not isinstance(source["repository"], str) or not source["repository"]:
            errors.append(f"{label} repository must be a non-empty string")
        if not isinstance(source["ref"], str) or not source["ref"]:
            errors.append(f"{label} ref must be a non-empty string")
        if not _safe_relative_source_path(source["path"]):
            errors.append(f"{label} path must be a safe repository-relative path")
        if not isinstance(source["digest"], str) or not DIGEST_RE.fullmatch(source["digest"]):
            errors.append(f"{label} digest must be a supported exact digest")
        if source["use"] not in SOURCE_USES:
            errors.append(f"{label} use must be one of {', '.join(sorted(SOURCE_USES))}")
        if not isinstance(source["changes"], str) or not source["changes"].strip():
            errors.append(f"{label} changes must explain the adaptation")
        license_id = source["license"]
        if not isinstance(license_id, str) or not (root / "licenses" / f"{license_id}.txt").is_file():
            errors.append(f"{label} missing licence file {license_id}.txt")
    for date_field in ("added", "reviewed"):
        value = metadata.get(date_field)
        try:
            _iso_date(value)
        except ValueError:
            errors.append(f"{metadata_path}: {date_field} must be an ISO date")
    deps = metadata.get("dependencies")
    if not isinstance(deps, dict) or set(deps) != {"skills", "tools"}:
        errors.append(f"{metadata_path}: dependencies must contain only skills and tools")
        deps = {}
    skill_deps, tool_deps = deps.get("skills", []), deps.get("tools", [])
    if not isinstance(skill_deps, list) or not all(isinstance(v, str) for v in skill_deps):
        errors.append(f"{metadata_path}: dependencies.skills must be a string list")
        skill_deps = []
    if len(set(skill_deps)) != len(skill_deps) or skill_id in skill_deps:
        errors.append(f"{metadata_path}: dependencies.skills contains a duplicate or self dependency")
    if not isinstance(tool_deps, list) or not all(isinstance(v, str) for v in tool_deps):
        errors.append(f"{metadata_path}: dependencies.tools must be a string list")
        tool_deps = []
    if len(set(tool_deps)) != len(tool_deps):
        errors.append(f"{metadata_path}: dependencies.tools contains a duplicate")
    for tool in tool_deps:
        if tool not in tools:
            errors.append(f"{metadata_path}: unknown tool dependency {tool}")
    for child in bundle.iterdir():
        if child.is_symlink():
            errors.append(f"{child}: symlinks are not allowed in owned bundles")
        if child.name not in BUNDLE_ENTRIES:
            errors.append(f"{child}: unsupported bundle entry")
    for child in bundle.rglob("*"):
        if child.is_symlink():
            errors.append(f"{child}: symlinks are not allowed in owned bundles")
    errors.extend(_markdown_errors(bundle))
    errors.extend(_unlinked_reference_errors(bundle))
    errors.extend(_missing_named_path_errors(bundle))
    for path in files_under(bundle):
        if path.suffix.lower() in {".md", ".json", ".yaml", ".yml", ".txt", ".py", ".sh"}:
            text = path.read_text(encoding="utf-8", errors="replace")
            for pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    errors.append(f"{path}: possible secret matching {pattern.pattern}")
    return errors, skill_deps


BACKTICK_TOKEN_RE = re.compile(r"`([^`\s]+)`")


def _nonempty_single_line(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip()) and "\n" not in value and "\r" not in value


def _validate_active_skill_ref(
    skill_id: Any,
    label: str,
    by_id: dict[str, dict[str, Any]],
) -> str | None:
    if not isinstance(skill_id, str) or not SKILL_ID_RE.fullmatch(skill_id):
        return f"{label} skill must be a valid skill id"
    if skill_id not in by_id:
        return f"{label} references unknown skill {skill_id}"
    if by_id[skill_id]["lifecycle"] != "skills":
        return f"{label} references inactive skill {skill_id} ({by_id[skill_id]['lifecycle']})"
    return None


def load_workflow_paths(
    root: Path = ROOT,
    by_id: dict[str, dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    paths_path = root / WORKFLOW_PATHS_FILE
    try:
        raw = read_json(paths_path)
    except CheckError as exc:
        return [], [str(exc)]
    if not isinstance(raw, dict):
        return [], [f"{paths_path}: must contain an object"]
    errors: list[str] = []
    extra_top = sorted(set(raw) - {"schema", "paths"})
    if extra_top:
        errors.append(f"{paths_path}: unexpected keys {', '.join(extra_top)}")
    if raw.get("schema") != 1:
        errors.append(f"{paths_path}: schema must be 1")
    entries = raw.get("paths")
    if not isinstance(entries, list):
        errors.append(f"{paths_path}: paths must be a list")
        return [], errors
    if by_id is None:
        by_id = {item["id"]: item for item in discover(root)}
    seen_situations: set[str] = set()
    validated: list[dict[str, Any]] = []
    for index, entry in enumerate(entries):
        label = f"{paths_path}: path {index + 1}"
        if not isinstance(entry, dict):
            errors.append(f"{label} must be an object")
            continue
        extra_entry = sorted(set(entry) - {"situation", "steps", "notes"})
        if extra_entry:
            errors.append(f"{label} unexpected keys {', '.join(extra_entry)}")
        situation = entry.get("situation")
        if not _nonempty_single_line(situation):
            errors.append(f"{label} situation must be a non-empty single-line string")
        else:
            key = situation.strip().casefold()
            if key in seen_situations:
                errors.append(f"{label} duplicate situation {situation!r}")
            seen_situations.add(key)
        if "notes" in entry:
            if not _nonempty_single_line(entry["notes"]):
                errors.append(f"{label} notes must be a non-empty single-line string")
            else:
                for token in BACKTICK_TOKEN_RE.findall(entry["notes"]):
                    if SKILL_ID_RE.fullmatch(token):
                        ref_error = _validate_active_skill_ref(token, f"{label} notes", by_id)
                        if ref_error:
                            errors.append(ref_error)
        steps = entry.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"{label} steps must be a non-empty list")
            continue
        for step_index, step in enumerate(steps):
            step_label = f"{label} step {step_index + 1}"
            if not isinstance(step, dict):
                errors.append(f"{step_label} must be an object")
                continue
            has_skill = "skill" in step
            has_text = "text" in step
            if has_skill == has_text:
                errors.append(f"{step_label} must define either skill or text")
                continue
            if has_skill:
                extra_step = sorted(set(step) - {"skill", "before", "label", "after"})
                if extra_step:
                    errors.append(f"{step_label} unexpected keys {', '.join(extra_step)}")
                ref_error = _validate_active_skill_ref(step["skill"], step_label, by_id)
                if ref_error:
                    errors.append(ref_error)
                for field in ("before", "label", "after"):
                    if field in step and not _nonempty_single_line(step[field]):
                        errors.append(f"{step_label} {field} must be a non-empty single-line string")
            else:
                extra_step = sorted(set(step) - {"text"})
                if extra_step:
                    errors.append(f"{step_label} unexpected keys {', '.join(extra_step)}")
                if not _nonempty_single_line(step["text"]):
                    errors.append(f"{step_label} text must be a non-empty single-line string")
        validated.append(entry)
    return ([] if errors else validated), errors


def render_workflow_step(step: dict[str, Any]) -> str:
    if "skill" in step:
        display = step.get("label") or f"`{step['skill']}`"
        parts = [part for part in (step.get("before"), display, step.get("after")) if part]
        return " ".join(parts)
    return step["text"]


def render_workflow_path(entry: dict[str, Any]) -> str:
    rendered = " → ".join(render_workflow_step(step) for step in entry["steps"])
    notes = entry.get("notes")
    if notes:
        separator = "" if notes.startswith((",", ";")) else "; "
        return f"{rendered}{separator}{notes}"
    return rendered


def render_readme_workflow_table(paths: Sequence[dict[str, Any]]) -> str:
    lines = ["| Situation | Usual path |", "|---|---|"]
    for entry in paths:
        situation = entry["situation"].replace("|", "\\|")
        usual_path = render_workflow_path(entry).replace("|", "\\|")
        lines.append(f"| {situation} | {usual_path} |")
    return "\n".join(lines)


def _readme_paths_span(text: str, readme_path: Path) -> tuple[int, int]:
    starts = list(re.finditer(rf"^{re.escape(README_PATHS_START)}$", text, re.MULTILINE))
    ends = list(re.finditer(rf"^{re.escape(README_PATHS_END)}$", text, re.MULTILINE))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise CheckError(
            f"{readme_path}: expected exactly one {README_PATHS_START} ... {README_PATHS_END} generated section"
        )
    return starts[0].start(), ends[0].end()


def render_readme_with_workflow_table(
    root: Path,
    paths: Sequence[dict[str, Any]],
) -> tuple[str, str]:
    readme_path = root / "README.md"
    try:
        current = readme_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise CheckError(f"{readme_path}: {exc}") from exc
    start, end = _readme_paths_span(current, readme_path)
    block = f"{README_PATHS_START}\n{render_readme_workflow_table(paths)}\n{README_PATHS_END}"
    desired = current[:start] + block + current[end:]
    return current, desired


def _has_workflows(root: Path) -> bool:
    bundle = root / WORKFLOWS_BUNDLE
    return (bundle / "SKILL.md").is_file() and (bundle / "metadata.json").is_file()


def _iso_date(value: object) -> date:
    """Parse a strict `YYYY-MM-DD` date; `date.fromisoformat` alone also accepts compact and week forms."""
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"not a YYYY-MM-DD date: {value!r}")
    return date.fromisoformat(value)


def _read_generated(path: Path) -> str | None:
    return path.read_text(encoding="utf-8") if path.is_file() and not path.is_symlink() else None


def _md_cell(text: str) -> str:
    # `frontmatter()` strips the surrounding quotes but keeps YAML `\"` escapes, so unescape them for display.
    return re.sub(r"\s+", " ", text.replace('\\"', '"')).strip().replace("|", "\\|")


def render_skill_catalogue(
    root: Path,
    paths: Sequence[dict[str, Any]],
) -> str:
    group_order = {group: index for index, group in enumerate(GROUPS)}
    active_bundles = sorted(
        (item for item in discover(root) if item["lifecycle"] == "skills"),
        key=lambda item: (group_order[item["group"]], item["id"]),
    )
    frontmatter_by_id: dict[str, dict[str, str]] = {}
    metadata_by_id: dict[str, dict[str, Any]] = {}
    input_dates: list[date] = []
    for item in active_bundles:
        skill_id = item["id"]
        try:
            frontmatter_by_id[skill_id] = frontmatter(item["path"] / "SKILL.md")
        except (OSError, UnicodeDecodeError) as exc:
            raise CheckError(f"{item['path'] / 'SKILL.md'}: {exc}") from exc
        metadata_path = item["path"] / "metadata.json"
        metadata = read_json(metadata_path)
        if not isinstance(metadata, dict):
            raise CheckError(f"{metadata_path}: must contain an object")
        invocation = metadata.get("invocation")
        if not isinstance(invocation, list) or not all(isinstance(mode, str) for mode in invocation):
            raise CheckError(f"{metadata_path}: invocation must be a list of strings")
        try:
            input_dates.extend(_iso_date(metadata.get(field)) for field in ("added", "reviewed"))
        except ValueError as exc:
            raise CheckError(f"{metadata_path}: {exc}") from exc
        metadata_by_id[skill_id] = metadata
    generated_date = max(input_dates).isoformat() if input_dates else "unknown"
    lines = [
        "# EKit Skill Catalogue",
        "",
        f"Generated: {generated_date} (the latest added or reviewed date among active skills; as fresh as the last EKit sync).",
        f"Active skills: {len(active_bundles)}",
        "",
        "## Active skills",
    ]
    by_group: dict[str, list[dict[str, Any]]] = {}
    for item in active_bundles:
        by_group.setdefault(item["group"], []).append(item)
    for group in GROUPS:
        items = by_group.get(group)
        if not items:
            continue
        lines.extend([
            "",
            f"### {group}",
            "",
            "| Skill | Invocation | Role | Added | Reviewed | Purpose | Brings in | Authority stop |",
            "|---|---|---|---|---|---|---|---|",
        ])
        for item in items:
            skill_id = item["id"]
            metadata = metadata_by_id[skill_id]
            invocation = ", ".join(metadata.get("invocation", []))
            role = str(metadata.get("role", "either"))
            added = str(metadata.get("added", ""))
            reviewed = str(metadata.get("reviewed", ""))
            purpose = _md_cell(frontmatter_by_id[skill_id].get("description", ""))
            dependencies = metadata.get("dependencies")
            dependency_skills = dependencies.get("skills") if isinstance(dependencies, dict) else None
            brings_in = (
                ", ".join(f"`{dep}`" for dep in sorted(dependency_skills) if isinstance(dep, str))
                if isinstance(dependency_skills, list) and dependency_skills
                else "none"
            )
            authority_stop = _md_cell(metadata["authority_stop"]) if "authority_stop" in metadata and isinstance(metadata["authority_stop"], str) else "No external side effects"
            lines.append(
                f"| `{skill_id}` | {_md_cell(invocation)} | {_md_cell(role)} | {_md_cell(added)} | {_md_cell(reviewed)} | {purpose} | {brings_in} | {authority_stop} |"
            )
    lines.extend([
        "",
        "## Workflow paths",
        "",
        render_readme_workflow_table(paths),
        "",
    ])
    return "\n".join(lines)


def catalog_plan(root: Path = ROOT) -> dict[Path, tuple[str, str]]:
    paths, errors = load_workflow_paths(root)
    if errors:
        raise CheckError("\n".join(errors))
    plan: dict[Path, tuple[str, str]] = {
        root / "README.md": render_readme_with_workflow_table(root, paths),
    }
    if _has_workflows(root):
        catalogue_path = root / SKILL_CATALOGUE_FILE
        relative = SKILL_CATALOGUE_FILE
        if any((root / part).is_symlink() for part in [relative, *relative.parents[:-1]]):
            raise CheckError(f"{catalogue_path}: generated Skill catalogue path must not pass through a symlink")
        current = _read_generated(catalogue_path) or ""
        desired = render_skill_catalogue(root, paths)
        plan[catalogue_path] = (current, desired)
    return plan


def catalog_apply(root: Path = ROOT) -> list[Path]:
    plan = catalog_plan(root)
    updated: list[Path] = []
    for path, (current, desired) in plan.items():
        if current != desired:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(desired, encoding="utf-8", newline="\n")
            updated.append(path)
    return updated


def always_loaded(root: Path = ROOT) -> dict[str, int]:
    """Characters every Claude cloud thread carries from EKit before any work, by part."""
    active = [item for item in discover(root) if item["lifecycle"] == "skills"]
    listing = sum(
        len(f"- ekit:{item['id']}: {_md_cell(frontmatter(item['path'] / 'SKILL.md').get('description', ''))}\n") for item in active
    )
    # Claude Code drops HTML comments from a rules file before the model sees it (checked 2026-12-29).
    rules = re.sub(r"<!--.*?-->\n?", "", _claude_rules(_job_routes(root), _skill_routing(root)), flags=re.S)
    return {
        "shared instructions": len((root / "config" / "AGENTS.md").read_text(encoding="utf-8")),
        "cloud rules": len((root / "config" / "claude-cloud-rules.md").read_text(encoding="utf-8")),
        "routing file": len(rules),
        "skill list": listing,
    }


def estimated_tokens(characters: int) -> int:
    return round(characters / CHARACTERS_PER_TOKEN)


def budget_errors(root: Path = ROOT) -> list[str]:
    """Fail above the always-loaded size in config/budget.json. Raising it is Elias's choice."""
    path = root / BUDGET_FILE
    try:
        budget = read_json(path)
    except CheckError as exc:
        return [str(exc)]
    keys = {"schema", "always_loaded_characters"}
    if not isinstance(budget, dict) or set(budget) != keys or any(type(value) is not int or value < 1 for value in budget.values()):
        return [f"{path}: must hold schema and always_loaded_characters as positive integers"]
    size, limit = sum(always_loaded(root).values()), budget["always_loaded_characters"]
    if size <= limit:
        return []
    return [f"{path}: always_loaded_characters is {size:,}, over the limit of {limit:,}; remove something, or ask Elias to raise it"]


def check_repo(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    tools_path = root / "config" / "tools.json"
    try:
        tools = read_json(tools_path)
    except CheckError as exc:
        errors.append(str(exc)); tools = {}
    if not isinstance(tools, dict):
        errors.append(f"{tools_path}: must contain an object"); tools = {}
    capabilities_path = root / "config" / "agent-capabilities.json"
    try:
        capabilities = read_json(capabilities_path)
    except CheckError as exc:
        errors.append(str(exc)); capabilities = {}
    if not isinstance(capabilities, dict) or capabilities.get("schema") != 1:
        errors.append(f"{capabilities_path}: expected a schema 1 object")
        capabilities = {}
    configured_agents = capabilities.get("agents", {})
    required_agents = {"codex", "claude-code", "opencode", "antigravity"}
    if not isinstance(configured_agents, dict) or set(configured_agents) != required_agents:
        errors.append(f"{capabilities_path}: agents must define Codex, Claude Code, OpenCode, and Antigravity")
    else:
        for agent_id, agent in configured_agents.items():
            if not isinstance(agent, dict):
                errors.append(f"{capabilities_path}: {agent_id} must be an object")
                continue
            for section in ("routing", "orchestration"):
                values = agent.get(section)
                if not isinstance(values, dict) or not values:
                    errors.append(f"{capabilities_path}: {agent_id}.{section} must be a non-empty object")
                    continue
                for capability_id, definition in values.items():
                    if not isinstance(definition, dict) or definition.get("status") not in CAPABILITY_STATUSES:
                        errors.append(f"{capabilities_path}: invalid status for {agent_id}.{section}.{capability_id}")
            entrypoint = agent.get("entrypoint")
            if not isinstance(entrypoint, dict) or entrypoint.get("kind") not in {"session", "executable"}:
                errors.append(f"{capabilities_path}: invalid entrypoint for {agent_id}")
    catalog_config = capabilities.get("catalog", {})
    if (
        not isinstance(catalog_config, dict)
        or not isinstance(catalog_config.get("chars_per_estimated_token"), int)
        or isinstance(catalog_config.get("chars_per_estimated_token"), bool)
        or catalog_config.get("chars_per_estimated_token", 0) < 1
    ):
        errors.append(f"{capabilities_path}: catalog.chars_per_estimated_token must be a positive integer")
    elif catalog_config.get("warning_threshold_tokens") is not None and (
        not isinstance(catalog_config.get("warning_threshold_tokens"), int)
        or isinstance(catalog_config.get("warning_threshold_tokens"), bool)
        or catalog_config.get("warning_threshold_tokens", 0) < 1
    ):
        errors.append(f"{capabilities_path}: catalog.warning_threshold_tokens must be null or a positive integer")
    for lifecycle in LIFECYCLES:
        base = root / lifecycle
        if not base.is_dir():
            if lifecycle == "skills":
                errors.append(f"{base}: skills directory is required")
            continue
        present = {p.name for p in base.iterdir() if p.is_dir()}
        errors.extend(f"{base / name}: unknown group" for name in sorted(present - set(GROUPS)))
    bundles = discover(root)
    by_id: dict[str, dict[str, Any]] = {}
    dependencies: dict[str, list[str]] = {}
    for item in bundles:
        bundle, skill_id = item["path"], item["id"]
        if not SKILL_ID_RE.fullmatch(skill_id):
            errors.append(f"{bundle}: invalid skill id")
        if skill_id in by_id:
            errors.append(f"duplicate skill id {skill_id}: {by_id[skill_id]['path']} and {bundle}")
        by_id[skill_id] = item
        item_errors, dependencies[skill_id] = _metadata_errors(root, item, tools)
        errors.extend(item_errors)
    active_ids = {item["id"] for item in bundles if item["lifecycle"] == "skills"}
    for item in bundles:
        for dependency in dependencies.get(item["id"], []):
            if dependency not in by_id:
                errors.append(f"{item['path']}: missing skill dependency {dependency}")
            elif item["lifecycle"] == "skills" and dependency not in active_ids:
                errors.append(f"{item['path']}: active skill depends on inactive {dependency}")
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(node: str, trail: list[str]) -> None:
        if node in visiting:
            cycle = trail[trail.index(node):] + [node] if node in trail else trail + [node]
            errors.append("skill dependency cycle: " + " -> ".join(cycle)); return
        if node in visited:
            return
        visiting.add(node)
        for nxt in dependencies.get(node, []):
            if nxt in active_ids:
                visit(nxt, trail + [node])
        visiting.remove(node); visited.add(node)
    for skill_id in sorted(active_ids):
        visit(skill_id, [])
    paths, path_errors = load_workflow_paths(root, by_id)
    errors.extend(path_errors)
    if not path_errors:
        try:
            current_readme, desired_readme = render_readme_with_workflow_table(root, paths)
        except CheckError as exc:
            errors.append(str(exc))
        else:
            if current_readme != desired_readme:
                errors.append(
                    f"{root / 'README.md'}: generated workflow table is stale; run `python3 scripts/skills.py catalog --apply`"
                )
        if _has_workflows(root):
            catalogue_path = root / SKILL_CATALOGUE_FILE
            try:
                desired_catalogue = render_skill_catalogue(root, paths)
            except CheckError as exc:
                errors.append(str(exc))
            else:
                if _read_generated(catalogue_path) != desired_catalogue:
                    errors.append(
                        f"{catalogue_path}: generated Skill catalogue is stale; run `python3 scripts/skills.py catalog --apply`"
                    )
    if not errors:
        errors.extend(budget_errors(root))
    if not errors and (root / CLAUDE_PLUGIN_DIR / ".claude-plugin" / "plugin.json").is_file():
        try:
            stale = claude_plugin_plan(root)
        except (CheckError, OSError) as exc:
            errors.append(str(exc))
        else:
            if stale:
                errors.append(
                    f"{root / CLAUDE_PLUGIN_DIR / 'skills'}: generated plugin skills are stale ({len(stale)} file(s)); "
                    "run `python3 scripts/skills.py claude-plugin --apply`"
                )
    return sorted(set(errors))


def _bundle_files(skill_id: str, bundle: Path) -> dict[str, Path]:
    """The files of one skill that get installed."""
    result: dict[str, Path] = {}
    for child in bundle.iterdir():
        if child.name not in RUNTIME_ENTRIES:
            continue
        if child.is_symlink():
            raise CheckError(f"{child}: symlinks are not allowed in the runtime projection")
        if child.is_file():
            result[f"{skill_id}/{child.name}"] = child
        else:
            for path in files_under(child):
                result[f"{skill_id}/{path.relative_to(bundle).as_posix()}"] = path
    return result


def active_projection(root: Path = ROOT) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for item in discover(root):
        if item["lifecycle"] != "skills":
            continue
        result.update(_bundle_files(item["id"], item["path"]))
    return result


def private_skills_root(root: Path = ROOT) -> Path | None:
    """The folder of skills kept in a private repository, when config/runtime.json names one and it's on this machine."""
    configured = read_json(root / "config" / "runtime.json").get("private_skills")
    if configured is None:
        return None
    if not isinstance(configured, str) or not configured.strip():
        raise CheckError("private_skills must be a path")
    folder = Path(os.path.expanduser(configured))
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise CheckError(f"{folder}: private_skills must be a real directory")
    return folder if folder.is_dir() else None


def private_bundles(root: Path = ROOT) -> dict[str, Path]:
    """Private skills by id. They join the shared runtime only: never the plugin, the catalogue or the routing rules."""
    folder = private_skills_root(root)
    if folder is None:
        return {}
    bundles = {path.name: path for path in sorted(folder.iterdir()) if path.is_dir() and not path.name.startswith(".")}
    for skill_id, bundle in bundles.items():
        if bundle.is_symlink():
            raise CheckError(f"{bundle}: a private skill must be a real directory")
        if not SKILL_ID_RE.fullmatch(skill_id) or not (bundle / "SKILL.md").is_file() or not (bundle / "metadata.json").is_file():
            raise CheckError(f"{bundle}: a private skill needs a valid id, SKILL.md and metadata.json")
        if frontmatter(bundle / "SKILL.md").get("name") != skill_id:
            raise CheckError(f"{bundle}: the skill's name must match its folder")
        metadata = read_json(bundle / "metadata.json")
        invocation = metadata.get("invocation") if isinstance(metadata, dict) else None
        if (
            not isinstance(invocation, list) or not invocation
            or not all(isinstance(value, str) and value in INVOCATIONS for value in invocation)
            or not isinstance(metadata.get("role"), str) or metadata["role"] not in ROLES
        ):
            raise CheckError(f"{bundle / 'metadata.json'}: a private skill needs a valid invocation and role")
    owned = {item["id"] for item in discover(root) if item["lifecycle"] == "skills"}
    overlap = sorted(set(bundles) & (owned | external_skill_ids(root)))
    if overlap:
        raise CheckError("private skill has the same id as an EKit or external skill: " + ", ".join(overlap))
    return bundles


def runtime_sources(root: Path = ROOT, *, private: dict[str, Path] | None = None) -> dict[str, Path]:
    """Every file the shared runtime installs, with the file it comes from."""
    result = active_projection(root)
    for skill_id, bundle in (private_bundles(root) if private is None else private).items():
        result.update(_bundle_files(skill_id, bundle))
    return result


def _opencode_skill_text(source: bytes, invocation: Sequence[str]) -> bytes:
    """Enable OpenCode V2 model loading for user-requested skills to the generated shared runtime."""
    if "explicit" not in invocation:
        return source
    try:
        text = source.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CheckError("explicit OpenCode skills must use UTF-8 frontmatter") from exc
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise CheckError("OpenCode projection requires SKILL.md frontmatter")
    try:
        end = next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
    except StopIteration as exc:
        raise CheckError("OpenCode projection found unclosed SKILL.md frontmatter") from exc

    newline = "\r\n" if any(line.endswith("\r\n") for line in lines[:end + 1]) else "\n"
    metadata_lines = [index for index, line in enumerate(lines[1:end], start=1) if re.match(r"^metadata\s*:", line)]
    if len(metadata_lines) > 1:
        raise CheckError("OpenCode projection found duplicate metadata fields")
    if not metadata_lines:
        lines[end:end] = [f"metadata:{newline}", f"  opencode/autoinvoke: true{newline}"]
        return "".join(lines).encode("utf-8")

    start = metadata_lines[0]
    if not re.fullmatch(r"metadata\s*:\s*(?:#.*)?(?:\r?\n)?", lines[start]):
        raise CheckError("OpenCode projection requires metadata to be a YAML mapping")
    stop = end
    for index in range(start + 1, end):
        line = lines[index]
        if line.strip() and not line[0].isspace() and not line.lstrip().startswith("#"):
            stop = index
            break
    keys = []
    for index in range(start + 1, stop):
        match = re.match(r"^(\s+)(?:['\"])?opencode/autoinvoke(?:['\"])?\s*:\s*(.*?)\s*(?:\r?\n)?$", lines[index])
        if match:
            keys.append((index, match.group(1)))
    if len(keys) > 1:
        raise CheckError("OpenCode projection found duplicate metadata.opencode/autoinvoke fields")
    if keys:
        index, indent = keys[0]
        ending = "\r\n" if lines[index].endswith("\r\n") else "\n" if lines[index].endswith("\n") else ""
        lines[index] = f"{indent}opencode/autoinvoke: true{ending}"
    else:
        lines.insert(stop, f"  opencode/autoinvoke: true{newline}")
    return "".join(lines).encode("utf-8")


@lru_cache(maxsize=1)
def opencode_major_version() -> int | None:
    executable = shutil.which("opencode")
    if not executable:
        return None
    try:
        result = subprocess.run(
            [executable, "--version"], capture_output=True, text=True, check=False, timeout=5,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode:
        return None
    match = re.search(r"\b(?:v)?(\d+)\.\d+", result.stdout + " " + result.stderr)
    return int(match.group(1)) if match else None


def runtime_projection(
    root: Path = ROOT, *, opencode_v2: bool | None = None, include_private: bool = True,
) -> dict[str, bytes]:
    """Return shared Agent Skills files with the minimal OpenCode runtime adapter.

    Checks and evals of this repository leave private skills out, so they give the same result on every machine.
    """
    if opencode_v2 is None:
        opencode_v2 = opencode_major_version() == 2
    private = private_bundles(root) if include_private else {}
    bundles = {item["id"]: item["path"] for item in discover(root) if item["lifecycle"] == "skills"} | private
    result: dict[str, bytes] = {}
    for relative, path in runtime_sources(root, private=private).items():
        content = path.read_bytes()
        parts = PurePosixPath(relative).parts
        if len(parts) == 2 and parts[1] == "SKILL.md":
            metadata = read_json(bundles[parts[0]] / "metadata.json")
            if opencode_v2:
                content = _opencode_skill_text(content, metadata["invocation"])
            content = _role_note(content, metadata["role"])
        result[relative] = content
    return result


def _role_note(source: bytes, role: str) -> bytes:
    """Carry a lead, engineer or principal declaration into the installed skill, because no host reads metadata.json."""
    if role not in {"lead", "engineer", "principal"}:
        return source
    ending = b"" if source.endswith(b"\n") else b"\n"
    note = (
        f"\nRole: this skill's phases call for the {role.capitalize()}. "
        "If this thread runs another role's model, name the role once and offer to switch; switch only on Elias's yes.\n"
    )
    return source + ending + note.encode("utf-8")


def desired_hashes(root: Path = ROOT) -> dict[str, str]:
    return {relative: bytes_hash(content) for relative, content in runtime_projection(root).items()}


def runtime_config(root: Path = ROOT) -> dict[str, Path]:
    raw = read_json(root / "config" / "runtime.json")
    required = {"skills", "global_agents", "backups"}
    if not isinstance(raw, dict) or not required <= set(raw) or not all(isinstance(raw.get(k), str) for k in required):
        raise CheckError(f"{root / 'config' / 'runtime.json'}: missing runtime paths")
    return {key: Path(os.path.expanduser(raw[key])) for key in required}


def opencode_runtime_config(root: Path = ROOT) -> dict[str, Path]:
    raw = read_json(root / "config" / "runtime.json")
    required = {"skills", "global_agents", "opencode_agents", "opencode_backups"}
    if not isinstance(raw, dict) or not required <= set(raw) or not all(isinstance(raw.get(key), str) for key in required):
        raise CheckError(f"{root / 'config' / 'runtime.json'}: missing OpenCode runtime paths")
    return {key: _absolute_claude_path(Path(raw[key])) for key in required}


def _absolute_path(path: Path) -> Path:
    return Path(os.path.abspath(os.path.expanduser(str(path))))


def _absolute_claude_path(path: Path) -> Path:
    return _absolute_path(path)


def claude_runtime_config(root: Path = ROOT) -> dict[str, Path]:
    raw = read_json(root / "config" / "runtime.json")
    required = {"skills", "global_agents", "claude_skills", "claude_runtime", "claude_rules", "claude_backups"}
    if not isinstance(raw, dict) or not required <= set(raw) or not all(isinstance(raw.get(key), str) for key in required):
        raise CheckError(f"{root / 'config' / 'runtime.json'}: missing Claude runtime paths")
    config = {key: _absolute_claude_path(Path(raw[key])) for key in required}
    for optional in ("claude_global", "claude_settings", "handoff_repo", "legacy_handoffs"):
        if isinstance(raw.get(optional), str):
            config[optional] = _absolute_claude_path(Path(raw[optional]))
    return config


@dataclass(frozen=True)
class SyncStatus:
    adds: list[str]
    changes: list[str]
    removes: list[str]
    drift: list[str]
    global_changed: bool
    global_drift: bool


def _runtime_hashes(target: Path) -> dict[str, str]:
    if not target.is_dir():
        return {}
    return {path.relative_to(target).as_posix(): file_hash(path) for path in files_under(target) if path.relative_to(target).as_posix() != MARKER}


def external_skill_ids(root: Path) -> set[str]:
    raw = read_json(root / "config" / "runtime.json").get("external_skills", [])
    if not isinstance(raw, list) or any(not isinstance(x, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", x) for x in raw):
        raise CheckError("external_skills must be a list of safe skill IDs")
    if len(raw) != len(set(raw)):
        raise CheckError("duplicate external skill ID")
    names = set(raw)
    owned = {item["id"] for item in discover(root) if item["lifecycle"] == "skills"}
    overlap = sorted(names & owned)
    if overlap:
        raise CheckError("external skill conflicts with EKit ownership: " + ", ".join(overlap))
    return names


def managed_runtime_hashes(root: Path, target: Path) -> dict[str, str]:
    external = external_skill_ids(root)
    return {path: digest for path, digest in _runtime_hashes(target).items() if PurePosixPath(path).parts[0] not in external}


def sync_status(root: Path, target: Path, global_target: Path | None = None) -> SyncStatus:
    desired, current = desired_hashes(root), managed_runtime_hashes(root, target)
    adds = sorted(set(desired) - set(current))
    removes = sorted(set(current) - set(desired))
    changes = sorted(key for key in set(desired) & set(current) if desired[key] != current[key])
    drift: list[str] = []
    global_drift = False
    marker_path = target / MARKER
    if target.exists() and any(target.iterdir()):
        if not marker_path.is_file():
            drift.append("runtime is unmarked")
        else:
            try:
                marker = read_json(marker_path)
                if marker.get("schema") != MARKER_SCHEMA or marker.get("repository") != "elias-agent-skills":
                    drift.append("runtime marker is invalid")
                previous = marker.get("files")
                if not isinstance(previous, dict):
                    drift.append("runtime marker file manifest is invalid"); previous = {}
                for relative, old_hash in previous.items():
                    if not _safe_relative_source_path(relative):
                        drift.append("runtime marker contains an unsafe path")
                        continue
                    if PurePosixPath(relative).parts[0] in external_skill_ids(root):
                        continue
                    path = target / relative
                    if not path.is_file() or file_hash(path) != old_hash:
                        drift.append(relative)
                if global_target is not None:
                    recorded = marker.get("global_agents")
                    if isinstance(recorded, str) and (
                        not global_target.is_file() or file_hash(global_target) != recorded
                    ):
                        global_drift = True
            except CheckError as exc:
                drift.append(str(exc))
    canonical_global = root / "config" / "AGENTS.md"
    global_changed = bool(global_target is not None and (not global_target.is_file() or file_hash(global_target) != file_hash(canonical_global)))
    return SyncStatus(adds, changes, removes, sorted(set(drift)), global_changed, global_drift)


def _assert_safe_target(path: Path, label: str) -> None:
    # Parent-directory symlinks (including macOS /tmp) are ordinary filesystem
    # layout. The managed target itself must be a real file or directory so the
    # atomic rename cannot replace an unexpected link destination.
    if path.is_symlink():
        raise CheckError(f"refusing a symlinked {label}")
    if path.exists() and label == "runtime target" and not path.is_dir():
        raise CheckError("runtime target exists but is not a directory")


def _verify_runtime(root: Path, target: Path, global_target: Path) -> None:
    expected, actual = desired_hashes(root), managed_runtime_hashes(root, target)
    if actual != expected:
        missing = sorted(set(expected) - set(actual)); extra = sorted(set(actual) - set(expected))
        changed = sorted(k for k in set(expected) & set(actual) if expected[k] != actual[k])
        raise CheckError(f"installed runtime verification failed (missing={missing}, changed={changed}, extra={extra})")
    if file_hash(global_target) != file_hash(root / "config" / "AGENTS.md"):
        raise CheckError("installed global AGENTS.md verification failed")
    marker = read_json(target / MARKER)
    if marker.get("files") != expected or marker.get("global_agents") != file_hash(global_target):
        raise CheckError("installed runtime marker verification failed")


def sync_apply(
    root: Path,
    target: Path,
    global_target: Path,
    backup_root: Path,
    *,
    adopt_unmanaged: bool = False,
) -> Path:
    errors = check_repo(root)
    if errors:
        raise CheckError("repository check failed:\n" + "\n".join(errors))
    _assert_safe_target(target, "runtime target"); _assert_safe_target(global_target, "global AGENTS.md target")
    status = sync_status(root, target, global_target)
    if status.drift and not (adopt_unmanaged and status.drift == ["runtime is unmarked"]):
        raise CheckError("runtime drift must be resolved before apply: " + ", ".join(status.drift))
    if status.global_drift:
        raise CheckError("global AGENTS.md was edited after the last sync")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    backup = backup_root / stamp
    backup.mkdir(parents=True, exist_ok=False)
    target.parent.mkdir(parents=True, exist_ok=True); global_target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f".{target.name}.stage-", dir=target.parent))
    old_runtime = target.parent / f".{target.name}.previous-{stamp}"
    global_stage = global_target.parent / f".{global_target.name}.stage-{stamp}"
    old_global = global_target.parent / f".{global_target.name}.previous-{stamp}"
    had_runtime, had_global = target.exists(), global_target.exists()
    runtime_installed = global_installed = False
    try:
        write_json(backup / "snapshot.json", {
            "schema": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "runtime_existed": had_runtime,
            "global_agents_existed": had_global,
            "runtime_files": _runtime_hashes(target) if had_runtime else {},
            "global_agents": file_hash(global_target) if had_global and global_target.is_file() else None,
        })
        sources, projection = runtime_sources(root), runtime_projection(root)
        external = external_skill_ids(root)
        external_before = {key: value for key, value in _runtime_hashes(target).items() if PurePosixPath(key).parts[0] in external}
        for skill_id in external:
            source = target / skill_id
            if source.is_symlink() or (source.exists() and not source.is_dir()):
                raise CheckError(f"external skill must be a real directory: {skill_id}")
            if source.exists():
                if any(path.is_symlink() for path in source.rglob("*")):
                    raise CheckError(f"external skill contains a symlink: {skill_id}")
                shutil.copytree(source, stage / skill_id, copy_function=shutil.copy2)
        if set(sources) != set(projection):
            raise CheckError("runtime projection paths disagree with source paths")
        for relative, content in projection.items():
            destination = stage / relative
            destination.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(sources[relative], destination)
            if destination.read_bytes() != content:
                destination.write_bytes(content)
        manifest = {relative: bytes_hash(projection[relative]) for relative in sorted(projection)}
        commit = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False).stdout.strip()
        write_json(stage / MARKER, {"schema": MARKER_SCHEMA, "repository": "elias-agent-skills", "source_commit": commit, "generated_at": datetime.now(timezone.utc).isoformat(), "files": manifest, "global_agents": file_hash(root / "config" / "AGENTS.md")})
        if had_runtime:
            shutil.copytree(target, backup / "skills", copy_function=shutil.copy2, symlinks=True)
            external_after = {key: value for key, value in _runtime_hashes(target).items() if PurePosixPath(key).parts[0] in external}
            if external_after != external_before:
                raise CheckError("external skills changed during sync; retry")
            os.replace(target, old_runtime)
        if had_global:
            shutil.copy2(global_target, backup / "AGENTS.md"); os.replace(global_target, old_global)
        os.replace(stage, target); runtime_installed = True
        shutil.copy2(root / "config" / "AGENTS.md", global_stage); os.replace(global_stage, global_target); global_installed = True
        _verify_runtime(root, target, global_target)
    except Exception:
        if runtime_installed and target.exists(): shutil.rmtree(target)
        if old_runtime.exists(): os.replace(old_runtime, target)
        if global_installed and global_target.exists(): global_target.unlink()
        if old_global.exists(): os.replace(old_global, global_target)
        shutil.rmtree(stage, ignore_errors=True); global_stage.unlink(missing_ok=True)
        raise
    else:
        if old_runtime.exists(): shutil.rmtree(old_runtime)
        old_global.unlink(missing_ok=True)
        return backup


@dataclass(frozen=True)
class ClaudeSyncStatus:
    adds: list[str]
    changes: list[str]
    removes: list[str]
    drift: list[str]
    skill_links_adds: list[str]
    skill_links_changes: list[str]
    skill_links_removes: list[str]
    rule_changed: bool
    conflicts: list[str]
    prerequisites: list[str]
    unsupported: list[str]
    global_link_changed: bool = False


@dataclass(frozen=True)
class AntigravitySyncStatus:
    rule_target: Path
    rule_changed: bool
    stale_rules: list[Path]
    profile_link_issues: list[str]
    skills_link: Path
    link_state: str  # current, missing, placeholder, drift or conflict
    link_changed: bool
    drift: list[str]
    conflicts: list[str]
    prerequisites: list[str]
    routing: dict[str, list[str]]
    limitations: list[str]


@dataclass(frozen=True)
class OpenCodeSyncStatus:
    changed: bool
    drift: list[str]
    conflicts: list[str]
    prerequisites: list[str]
    routing: dict[str, list[str]]
    limitations: list[str]
    version: int | None


def _claude_hash_text(value: str) -> str:
    return _claude_hash_bytes(value.encode("utf-8"))


def _claude_hash_bytes(value: bytes) -> str:
    return bytes_hash(value)


def _claude_paths_overlap(left: Path, right: Path) -> bool:
    return _paths_overlap(left, right)


def _paths_overlap(left: Path, right: Path) -> bool:
    left_path, right_path = left.resolve(strict=False), right.resolve(strict=False)
    return left_path == right_path or left_path in right_path.parents or right_path in left_path.parents


def _claude_frontmatter_lines(source: str) -> tuple[list[str], int]:
    """Return the lines of a SKILL.md and the index of the line that closes its frontmatter."""
    lines = source.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise CheckError("Claude projection requires SKILL.md frontmatter")
    try:
        return lines, next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
    except StopIteration as exc:
        raise CheckError("Claude projection found unclosed SKILL.md frontmatter") from exc


def _claude_skill_text(source: str, invocation: Sequence[str]) -> str:
    """Keep owned skills model-loadable without changing their body."""
    lines, end = _claude_frontmatter_lines(source)
    key_pattern = re.compile(r"^\s*disable-model-invocation\s*:")
    found = False
    output = [lines[0]]
    for line in lines[1:end]:
        if key_pattern.match(line):
            if found:
                raise CheckError("Claude projection found duplicate disable-model-invocation fields")
            found = True
        else:
            output.append(line)
    output.extend(lines[end:])
    return "".join(output)


def _invocation_routing(
    invocation_by_id: dict[str, Sequence[str]], role_by_id: dict[str, str] | None = None,
) -> dict[str, list[str]]:
    roles = role_by_id or {}
    return {
        "lead": sorted(skill_id for skill_id, role in roles.items() if role == "lead"),
        "engineer": sorted(skill_id for skill_id, role in roles.items() if role == "engineer"),
        "principal": sorted(skill_id for skill_id, role in roles.items() if role == "principal"),
        "automatic": sorted(
            skill_id for skill_id, invocation in invocation_by_id.items()
            if "automatic" in invocation and "explicit" not in invocation
        ),
        "explicit": sorted(
            skill_id for skill_id, invocation in invocation_by_id.items()
            if "explicit" in invocation
        ),
        "supporting_only": sorted(
            skill_id for skill_id, invocation in invocation_by_id.items()
            if "supporting" in invocation and "automatic" not in invocation and "explicit" not in invocation
        ),
    }


def claude_projection(root: Path = ROOT) -> tuple[dict[str, bytes], dict[str, list[str]]]:
    bundles = {item["id"]: item for item in discover(root) if item["lifecycle"] == "skills"}
    metadata_by_id = {skill_id: read_json(item["path"] / "metadata.json") for skill_id, item in bundles.items()}
    invocation_by_id = {skill_id: metadata["invocation"] for skill_id, metadata in metadata_by_id.items()}
    files: dict[str, bytes] = {}
    for relative, source in active_projection(root).items():
        path = PurePosixPath(relative)
        content = source.read_bytes()
        if len(path.parts) == 2 and path.name == "SKILL.md":
            content = _claude_skill_text(content.decode("utf-8"), invocation_by_id[path.parts[0]]).encode("utf-8")
        files[relative] = content
    return files, _invocation_routing(invocation_by_id, {skill_id: metadata["role"] for skill_id, metadata in metadata_by_id.items()})


def claude_installed_projection(root: Path = ROOT) -> tuple[dict[str, bytes], dict[str, list[str]]]:
    """What claude-sync installs under ~/.claude: no skill files, since Claude gets the skills from the ekit plugin."""
    return {}, _skill_routing(root)


CLAUDE_PLUGIN_NOTE = (
    "> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, "
    "such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.\n"
)


def claude_plugin_projection(root: Path = ROOT) -> dict[str, bytes]:
    """The ekit plugin's skills: the Claude copy of every active skill, without the Codex-only agents/ metadata.
    Each SKILL.md opens with a note on the ekit: names, because chats and Cowork load no EKit instructions."""
    projection, routing = claude_projection(root)
    role_by_id = {skill_id: role for role in ("lead", "engineer", "principal") for skill_id in routing[role]}
    files: dict[str, bytes] = {}
    for relative, content in projection.items():
        parts = PurePosixPath(relative).parts
        if parts[1] == "agents":
            continue
        if parts[1:] == ("SKILL.md",):
            lines, end = _claude_frontmatter_lines(content.decode("utf-8"))
            header, body = "".join(lines[:end + 1]), "".join(lines[end + 1:])
            content = f"{header}\n{CLAUDE_PLUGIN_NOTE}\n{body.lstrip()}".encode("utf-8")
            content = _role_note(content, role_by_id.get(parts[0], "either"))
        files[relative] = content
    return files


def _execute_bits(path: Path) -> int:
    return path.stat().st_mode & 0o111


def _claude_plugin_changes(root: Path, desired: dict[str, bytes]) -> dict[str, str]:
    target = root / CLAUDE_PLUGIN_DIR / "skills"
    # Every folder from the repository down must be real, so the generator can't reach outside it.
    ancestors = [root / part for part in [*reversed(CLAUDE_PLUGIN_DIR.parents[:-1]), CLAUDE_PLUGIN_DIR]]
    links = [path for path in (*ancestors, target, *(target.rglob("*") if target.is_dir() else ())) if path.is_symlink()]
    if links:
        raise CheckError(f"{links[0]}: the plugin folder and its generated skills must not contain symlinks")
    current = {path.relative_to(target).as_posix(): path for path in files_under(target)} if target.is_dir() else {}
    sources = active_projection(root)
    plan = {relative: "add" for relative in desired.keys() - current.keys()}
    plan.update({relative: "remove" for relative in current.keys() - desired.keys()})
    plan.update({
        relative: "change" for relative in desired.keys() & current.keys()
        if desired[relative] != current[relative].read_bytes()
        or _execute_bits(current[relative]) != _execute_bits(sources[relative])
    })
    return dict(sorted(plan.items()))


def claude_plugin_plan(root: Path = ROOT) -> dict[str, str]:
    """Return each plugin skill file that differs from its source, with the action that fixes it."""
    return _claude_plugin_changes(root, claude_plugin_projection(root))


def claude_plugin_apply(root: Path = ROOT) -> dict[str, str]:
    target = root / CLAUDE_PLUGIN_DIR / "skills"
    desired = claude_plugin_projection(root)
    plan = _claude_plugin_changes(root, desired)
    sources = active_projection(root)
    # Remove first, so a folder can give way to a file of the same name.
    for relative, action in sorted(plan.items(), key=lambda item: item[1] != "remove"):
        path = target / relative
        if action == "remove":
            path.unlink()
            while path.parent != target and not any(path.parent.iterdir()):
                path = path.parent
                path.rmdir()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            # A new file swapped in, so a hard link elsewhere keeps its content.
            handle, name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
            temporary = Path(name)
            try:
                with os.fdopen(handle, "wb") as stream:
                    stream.write(desired[relative])
                shutil.copymode(sources[relative], temporary)
                os.replace(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)
    return plan


def claude_plugin_settings_errors(settings_path: Path) -> list[str]:
    """The Mac must load the ekit plugin from this checkout's marketplace, and not the account's copy as well."""
    settings = read_json(settings_path) if settings_path.is_file() else {}
    enabled = settings.get("enabledPlugins", {}) if isinstance(settings, dict) else {}
    errors = []
    if not isinstance(enabled, dict) or enabled.get("ekit@elias-agent-skills") is not True:
        errors.append("the ekit plugin is not enabled: run `claude plugin install ekit@elias-agent-skills`")
    if isinstance(enabled, dict) and enabled.get("ekit@synced") is not False:
        errors.append("the account's copy of the ekit plugin is not turned off here: run `claude plugin disable ekit@synced`")
    return errors


def _job_routes(root: Path) -> str:
    """The whole jobs in config/paths.json, one line for each skill they start with."""
    paths, errors = load_workflow_paths(root)
    if errors:
        raise CheckError("\n".join(errors))
    starts = [(entry["situation"], next((step["skill"] for step in entry["steps"] if "skill" in step), None)) for entry in paths]
    jobs: dict[str, list[str]] = {}
    for situation, skill in starts:
        if skill:
            jobs.setdefault(skill, []).append(situation[0].lower() + situation[1:])
    return "".join(f"- `{skill}`: {'; '.join(situations)}\n" for skill, situations in jobs.items())


ROUTING_POLICY = (
    "A skill, or the part of one, described as \"On request\" runs only when Elias names it or clearly asks for what it does, in ordinary words; "
    "discussing or quoting it isn't asking. Loading a skill grants no authority.\n"
)


def _supporting_rule(routing: dict[str, list[str]]) -> str:
    names = ", ".join(f"`{skill_id}`" for skill_id in routing["supporting_only"])
    return f"These only support the skill that owns the job, and never own one: {names}.\n" if names else ""


def _claude_rules(job_routes: str, routing: dict[str, list[str]]) -> str:
    def list_ids(values: list[str]) -> str:
        return ", ".join(f"`{skill_id}`" for skill_id in values) if values else "(none)"

    supporting = "\n".join(f"- `{skill_id}`" for skill_id in routing["supporting_only"]) or "- (none)"
    return (
        "# EKit skill routing\n\n"
        "Generated by `ekit`. Its skills are listed as `ekit:<name>`: `verify` means `ekit:verify`, not another plugin's skill of that name. "
        "Follow each project's `AGENTS.md`; read it if it isn't loaded, and a nested one before editing its folder.\n\n"
        "Start a whole job with its skill. A small settled change goes straight to `implement`.\n\n"
        f"{job_routes}\n"
        f"{ROUTING_POLICY}\n"
        f"{_supporting_rule(routing)}\n"
        # Data for the elias-mods skill guard, not guidance.
        "<!--\n"
        f"- Automatically selectable skills: {list_ids(routing['automatic'])}\n"
        f"- Skills requiring explicit invocation: {list_ids(routing['explicit'])}\n\n"
        "## Supporting-only skills\n\n"
        f"{supporting}\n"
        "-->\n"
    )


def _skill_routing(root: Path) -> dict[str, list[str]]:
    metadata_by_id = {
        item["id"]: read_json(item["path"] / "metadata.json")
        for item in discover(root) if item["lifecycle"] == "skills"
    }
    return _invocation_routing(
        {skill_id: metadata["invocation"] for skill_id, metadata in metadata_by_id.items()},
        {skill_id: metadata["role"] for skill_id, metadata in metadata_by_id.items()},
    )


def _without_sections(text: str, headings: tuple[str, ...]) -> str:
    """Drop each named level-two section, up to the next level-two heading or the end."""
    for heading in headings:
        text = re.sub(rf"^## {re.escape(heading)}\n.*?(?=^## |\Z)", "", text, flags=re.MULTILINE | re.DOTALL)
    return text


def _managed_routing_instructions(
    root: Path, heading: str, discovery: str, omit: tuple[str, ...] = (),
) -> tuple[bytes, dict[str, list[str]]]:
    routing = _skill_routing(root)
    suffix = (
        f"## {heading}\n\n"
        f"Generated by `ekit`; change it there. {discovery}\n\n"
        "Start a whole job with its skill. A small settled change goes straight to `implement`.\n\n"
        f"{_job_routes(root)}\n"
        f"{ROUTING_POLICY}\n"
        f"{_supporting_rule(routing)}"
    )
    canonical = _without_sections((root / "config" / "AGENTS.md").read_text(encoding="utf-8"), omit).encode("utf-8")
    ending = b"\n" if not canonical.endswith(b"\n") else b""
    return canonical + ending + b"\n" + suffix.encode("utf-8"), routing


def opencode_instructions(root: Path = ROOT) -> tuple[bytes, dict[str, list[str]]]:
    return _managed_routing_instructions(
        root,
        "Managed OpenCode skill routing",
        "The skills are in `~/.agents/skills`.",
    )


def _opencode_managed_content(body: bytes) -> bytes:
    digest = hashlib.sha256(body).hexdigest().encode("ascii")
    return b"<!-- elias-agent-skills opencode managed v1 sha256:" + digest + b" -->\n" + body


def _opencode_marker_drift(content: bytes) -> str | None:
    match = OPENCODE_FILE_MARKER.match(content)
    if not match:
        if content.startswith(b"<!-- elias-agent-skills opencode managed"):
            return "OpenCode AGENTS.md managed marker is invalid"
        return "OpenCode AGENTS.md is not marked as managed"
    if bytes_hash(content[match.end():]) != "sha256:" + match.group(1).decode("ascii"):
        return "OpenCode AGENTS.md was edited after the last managed sync"
    return None


def _shared_runtime_prerequisites(root: Path, skills_target: Path, global_target: Path) -> list[str]:
    shared = sync_status(root, skills_target, global_target)
    prerequisites: list[str] = []
    if shared.drift:
        prerequisites.append("shared Agent Skills runtime has drift; inspect it and run `python3 scripts/skills.py sync --apply`")
    if shared.adds or shared.changes or shared.removes:
        prerequisites.append("shared Agent Skills runtime needs sync; run `python3 scripts/skills.py sync --apply` first")
    if shared.global_changed or shared.global_drift:
        prerequisites.append("canonical global AGENTS.md needs sync; run `python3 scripts/skills.py sync --apply` first")
    return prerequisites


def opencode_sync_status(
    root: Path,
    agents_target: Path,
    skills_target: Path,
    global_target: Path,
    *,
    backup_root: Path | None = None,
) -> OpenCodeSyncStatus:
    agents_target = _absolute_claude_path(agents_target)
    skills_target = _absolute_claude_path(skills_target)
    global_target = _absolute_claude_path(global_target)
    backup_root = _absolute_claude_path(backup_root) if backup_root else None
    body, routing = opencode_instructions(root)
    desired = _opencode_managed_content(body)
    conflicts: list[str] = []
    drift: list[str] = []
    if agents_target.is_symlink():
        conflicts.append("OpenCode AGENTS.md target must be a regular file, not a symlink")
    elif agents_target.exists() and not agents_target.is_file():
        conflicts.append("OpenCode AGENTS.md target exists but is not a regular file")
    elif agents_target.is_file():
        error = _opencode_marker_drift(agents_target.read_bytes())
        if error == "OpenCode AGENTS.md is not marked as managed":
            conflicts.append("OpenCode AGENTS.md already exists and is not owned by this sync")
        elif error:
            drift.append(error)
    managed_targets = (
        ("OpenCode AGENTS.md", agents_target),
        ("shared Agent Skills runtime", skills_target),
        ("Codex global AGENTS.md", global_target),
        ("canonical AGENTS.md", root / "config" / "AGENTS.md"),
    )
    for index, (left_name, left_path) in enumerate(managed_targets):
        for right_name, right_path in managed_targets[index + 1:]:
            if _paths_overlap(left_path, right_path):
                conflicts.append(f"{left_name} and {right_name} targets must be separate")
    if backup_root:
        if backup_root.is_symlink() or (backup_root.exists() and not backup_root.is_dir()):
            conflicts.append("OpenCode backup path must be a real directory")
        if any(_paths_overlap(backup_root, path) for _, path in managed_targets):
            conflicts.append("OpenCode backup directory must be separate from managed targets")
        if _paths_overlap(backup_root, root.resolve(strict=False)):
            conflicts.append("OpenCode backup directory must be outside the canonical repository")
    if _paths_overlap(agents_target, root.resolve(strict=False)):
        conflicts.append("OpenCode global AGENTS.md target must be outside the canonical repository")
    changed = not agents_target.is_file() or agents_target.read_bytes() != desired
    version = opencode_major_version()
    limitations = []
    if routing["explicit"]:
        limitations.append("User-requested workflow recognition is model-guided through descriptions and instructions, not host-enforced.")
    if routing["supporting_only"]:
        limitations.append("OpenCode has no native supporting-only invocation mode; generated AGENTS.md guidance is not enforced.")
    return OpenCodeSyncStatus(
        changed,
        drift,
        conflicts,
        _shared_runtime_prerequisites(root, skills_target, global_target),
        routing,
        limitations,
        version,
    )


def _verify_opencode(
    root: Path,
    agents_target: Path,
    skills_target: Path,
    global_target: Path,
) -> None:
    expected, _ = opencode_instructions(root)
    actual = agents_target.read_bytes()
    marker = OPENCODE_FILE_MARKER.match(actual)
    if not marker or actual[marker.end():] != expected:
        raise CheckError("OpenCode global AGENTS.md verification failed")
    errors = _shared_runtime_prerequisites(root, skills_target, global_target)
    if errors:
        raise CheckError("OpenCode shared skill runtime verification failed: " + "; ".join(errors))


def opencode_sync_apply(
    root: Path,
    agents_target: Path,
    skills_target: Path,
    global_target: Path,
    backup_root: Path,
) -> Path | None:
    errors = check_repo(root)
    if errors:
        raise CheckError("repository check failed:\n" + "\n".join(errors))
    status = opencode_sync_status(
        root, agents_target, skills_target, global_target, backup_root=backup_root,
    )
    if status.conflicts:
        raise CheckError("OpenCode sync conflict: " + "; ".join(status.conflicts))
    if status.drift:
        raise CheckError("OpenCode runtime drift must be resolved before apply: " + "; ".join(status.drift))
    if status.prerequisites:
        raise CheckError("OpenCode sync prerequisites are not met: " + "; ".join(status.prerequisites))
    if not status.changed:
        return None

    agents_target = _absolute_claude_path(agents_target)
    backup_root = _absolute_claude_path(backup_root)
    body, _ = opencode_instructions(root)
    desired = _opencode_managed_content(body)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    backup = backup_root / stamp
    backup.mkdir(parents=True, exist_ok=False)
    agents_target.parent.mkdir(parents=True, exist_ok=True)
    stage = agents_target.parent / f".{agents_target.name}.stage-{stamp}"
    old = agents_target.parent / f".{agents_target.name}.previous-{stamp}"
    had_target = agents_target.exists()
    installed = False
    try:
        write_json(backup / "snapshot.json", {
            "schema": 1,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "agents_target": str(agents_target),
            "target_existed": had_target,
            "target_hash": file_hash(agents_target) if had_target else None,
            "shared_skills_target": str(skills_target),
        })
        if had_target:
            shutil.copy2(agents_target, backup / "AGENTS.md")
            os.replace(agents_target, old)
        stage.write_bytes(desired)
        os.replace(stage, agents_target)
        installed = True
        _verify_opencode(root, agents_target, skills_target, global_target)
    except Exception:
        if installed and agents_target.exists():
            agents_target.unlink()
        if old.exists():
            os.replace(old, agents_target)
        stage.unlink(missing_ok=True)
        raise
    else:
        old.unlink(missing_ok=True)
        return backup


def opencode_doctor(
    root: Path,
    agents_target: Path,
    skills_target: Path,
    global_target: Path,
    *,
    backup_root: Path | None = None,
) -> list[str]:
    status = opencode_sync_status(
        root, agents_target, skills_target, global_target, backup_root=backup_root,
    )
    errors = check_repo(root)
    errors.extend(status.conflicts)
    errors.extend(status.drift)
    errors.extend(status.prerequisites)
    if status.changed:
        errors.append("OpenCode global AGENTS.md differs from the canonical projection")
    return sorted(set(errors))


def antigravity_runtime_config(root: Path = ROOT) -> dict[str, Path]:
    raw = read_json(root / "config" / "runtime.json")
    required = {"skills", "global_agents", "antigravity_config", "antigravity_backups", "t3_settings"}
    if not isinstance(raw, dict) or not required <= set(raw) or not all(isinstance(raw.get(key), str) for key in required):
        raise CheckError(f"{root / 'config' / 'runtime.json'}: missing Antigravity runtime paths")
    config = {key: _absolute_path(Path(raw[key])) for key in required}
    # T3 Code stores provider profiles next to its userdata settings file.
    config["t3_antigravity_profiles"] = config["t3_settings"].parent / "providers" / "antigravity"
    return config


def antigravity_instructions(root: Path = ROOT) -> tuple[bytes, dict[str, list[str]]]:
    return _managed_routing_instructions(
        root,
        "Managed Antigravity skill routing",
        "The skills are in `~/.gemini/config/skills`. Where one names Codex or Claude Code syntax, such as `$skill` or `/skill`, load the skill by name instead.",
        omit=ANTIGRAVITY_OMITTED_SECTIONS,
    )


def _antigravity_managed_content(body: bytes) -> bytes:
    digest = hashlib.sha256(body).hexdigest().encode("ascii")
    return b"<!-- ekit antigravity managed v1 sha256:" + digest + b" -->\n" + body


def _antigravity_marker_drift(content: bytes) -> str | None:
    match = ANTIGRAVITY_FILE_MARKER.match(content)
    if not match:
        if content.startswith(b"<!-- ekit antigravity managed"):
            return "managed marker is invalid"
        return "not marked as managed"
    if bytes_hash(content[match.end():]) != "sha256:" + match.group(1).decode("ascii"):
        return "edited after the last managed sync"
    return None


def _antigravity_symlink_matches(link: Path, expected: Path) -> tuple[bool, Path]:
    resolved = Path(os.path.abspath(os.path.join(link.parent, os.readlink(link))))
    matches = resolved == expected or resolved.resolve(strict=False) == expected.resolve(strict=False)
    return matches, resolved


def _classify_antigravity_rule_file(path: Path) -> tuple[str | None, str | None]:
    """Return (kind, detail) for a regular file: ('managed', None), ('drift', reason), ('unmanaged', reason), or (None, None)."""
    if path.is_symlink() or not path.is_file():
        return None, None
    error = _antigravity_marker_drift(path.read_bytes())
    if error is None:
        return "managed", None
    if error == "not marked as managed":
        return "unmanaged", error
    return "drift", error


def _atomic_write_bytes(target: Path, content: bytes, stage: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        stage.write_bytes(content)
        os.replace(stage, target)
    except Exception:
        stage.unlink(missing_ok=True)
        raise


def antigravity_sync_status(
    root: Path,
    config_dir: Path,
    profiles_root: Path,
    skills_target: Path,
    global_target: Path,
    *,
    backup_root: Path | None = None,
) -> AntigravitySyncStatus:
    config_dir = _absolute_path(config_dir)
    # Global rules live at ~/.gemini/GEMINI.md (parent of ~/.gemini/config) so T3 0.1.11+ links them into profiles.
    rule_target = config_dir.parent / "GEMINI.md"
    profiles_root = _absolute_path(profiles_root)
    skills_target = _absolute_path(skills_target)
    global_target = _absolute_path(global_target)
    backup_root = _absolute_path(backup_root) if backup_root else None
    body, routing = antigravity_instructions(root)
    desired = _antigravity_managed_content(body)
    conflicts: list[str] = []
    drift: list[str] = []
    stale_rules: list[Path] = []
    profile_link_issues: list[str] = []
    if len(desired) > ANTIGRAVITY_RULE_BYTES:
        conflicts.append(f"Antigravity rule is {len(desired)} bytes; Antigravity truncates rule files over {ANTIGRAVITY_RULE_BYTES}")
    if rule_target.is_symlink():
        conflicts.append(f"Antigravity rule target {rule_target} must be a regular file, not a symlink")
    elif rule_target.exists() and not rule_target.is_file():
        conflicts.append(f"Antigravity rule target {rule_target} exists but is not a regular file")
    else:
        kind, detail = _classify_antigravity_rule_file(rule_target)
        if kind == "unmanaged":
            conflicts.append(f"Antigravity rule {rule_target} already exists and is not owned by this sync")
        elif kind == "drift":
            drift.append(f"Antigravity rule {rule_target} {detail}")
    rule_changed = True
    if not rule_target.is_symlink() and rule_target.is_file():
        rule_changed = rule_target.read_bytes() != desired
    if _paths_overlap(rule_target, root.resolve(strict=False)):
        conflicts.append(f"Antigravity rule target {rule_target} must be outside the canonical repository")

    legacy_cli_rule = config_dir / "GEMINI.md"
    legacy_kind, legacy_detail = _classify_antigravity_rule_file(legacy_cli_rule)
    if legacy_kind == "managed":
        stale_rules.append(legacy_cli_rule)
    elif legacy_kind == "drift":
        drift.append(f"Stale Antigravity rule {legacy_cli_rule} {legacy_detail}")

    if profiles_root.is_symlink() or (profiles_root.exists() and not profiles_root.is_dir()):
        conflicts.append(f"T3 Antigravity profiles path {profiles_root} must be a real directory")
    elif profiles_root.is_dir():
        profiles = sorted(
            child
            for child in profiles_root.iterdir()
            if not child.name.startswith(".") and child.is_dir() and not child.is_symlink()
        )
        for profile in profiles:
            profile_config_rule = profile / "config" / "GEMINI.md"
            cfg_kind, cfg_detail = _classify_antigravity_rule_file(profile_config_rule)
            if cfg_kind == "managed":
                stale_rules.append(profile_config_rule)
            elif cfg_kind == "drift":
                drift.append(f"Stale Antigravity profile rule {profile_config_rule} {cfg_detail}")

            profile_link = profile / "GEMINI.md"
            if profile_link.is_symlink():
                matches, resolved = _antigravity_symlink_matches(profile_link, rule_target)
                if not matches:
                    profile_link_issues.append(
                        f"T3 Antigravity profile link {profile_link} points to {resolved}, not {rule_target}"
                    )
            elif profile_link.is_file():
                root_kind, root_detail = _classify_antigravity_rule_file(profile_link)
                if root_kind == "managed":
                    stale_rules.append(profile_link)
                    profile_link_issues.append(
                        f"T3 Antigravity profile {profile} holds a stale managed file at {profile_link} instead of linking to {rule_target}"
                    )
                elif root_kind == "drift":
                    drift.append(f"Stale Antigravity profile rule {profile_link} {root_detail}")
                    profile_link_issues.append(
                        f"T3 Antigravity profile {profile} holds an edited managed file at {profile_link} instead of linking to {rule_target}"
                    )
                else:
                    profile_link_issues.append(
                        f"T3 Antigravity profile {profile} has a real file at {profile_link}; T3 will not replace it with a link to {rule_target}"
                    )
            elif profile_link.exists():
                profile_link_issues.append(
                    f"T3 Antigravity profile path {profile_link} exists and is not a link to {rule_target}"
                )
            else:
                profile_link_issues.append(
                    f"T3 Antigravity profile {profile} does not link {profile_link} to {rule_target}; start a fresh Antigravity thread in T3 Code (0.1.11+) so T3 creates the link"
                )

    skills_link = config_dir / "skills"
    link_state = "missing"
    if skills_link.is_symlink():
        matches, resolved = _antigravity_symlink_matches(skills_link, skills_target)
        if matches:
            link_state = "current"
        else:
            link_state = "drift"
            drift.append(f"Antigravity skills link {skills_link} points to {resolved}, not {skills_target}")
    elif skills_link.exists():
        if skills_link.is_dir() and not any(skills_link.iterdir()):
            link_state = "placeholder"  # an empty folder left by the harness; apply replaces it
        else:
            link_state = "conflict"
            conflicts.append(f"Antigravity skills path {skills_link} already exists and is not a link to the shared runtime")
    link_changed = link_state != "current"
    if (
        _paths_overlap(config_dir, skills_target)
        or _paths_overlap(config_dir, global_target)
        or _paths_overlap(rule_target, skills_target)
        or _paths_overlap(rule_target, global_target)
    ):
        conflicts.append("Antigravity config directory and the shared runtime targets must be separate")
    if backup_root:
        if backup_root.is_symlink() or (backup_root.exists() and not backup_root.is_dir()):
            conflicts.append("Antigravity backup path must be a real directory")
        if any(_paths_overlap(backup_root, path) for path in (rule_target, *stale_rules, skills_link, skills_target, global_target)):
            conflicts.append("Antigravity backup directory must be separate from managed targets")
        if _paths_overlap(backup_root, root.resolve(strict=False)):
            conflicts.append("Antigravity backup directory must be outside the canonical repository")
    limitations = [
        "User-requested workflow recognition is model-guided through descriptions and instructions, not host-enforced.",
        "Antigravity has no native supporting-only invocation mode; generated rule guidance is not enforced.",
        "T3 Code's Antigravity sessions have no watch_pull_request; delivery polls PR state instead.",
    ]
    return AntigravitySyncStatus(
        rule_target,
        rule_changed,
        stale_rules,
        profile_link_issues,
        skills_link,
        link_state,
        link_changed,
        drift,
        conflicts,
        _shared_runtime_prerequisites(root, skills_target, global_target),
        routing,
        limitations,
    )


def _verify_antigravity(
    root: Path,
    rule_target: Path,
    removed_stale_rules: Sequence[Path],
    skills_link: Path,
    skills_target: Path,
    global_target: Path,
) -> None:
    expected, _ = antigravity_instructions(root)
    if rule_target.is_symlink() or not rule_target.is_file():
        raise CheckError(f"Antigravity rule verification failed: {rule_target}")
    actual = rule_target.read_bytes()
    marker = ANTIGRAVITY_FILE_MARKER.match(actual)
    if not marker or actual[marker.end():] != expected:
        raise CheckError(f"Antigravity rule verification failed: {rule_target}")
    for stale in removed_stale_rules:
        if stale.exists() or stale.is_symlink():
            raise CheckError(f"Stale Antigravity rule removal verification failed: {stale}")
    if not skills_link.is_symlink() or not _antigravity_symlink_matches(skills_link, _absolute_path(skills_target))[0]:
        raise CheckError("Antigravity skills link verification failed")
    errors = _shared_runtime_prerequisites(root, skills_target, global_target)
    if errors:
        raise CheckError("Antigravity shared skill runtime verification failed: " + "; ".join(errors))


def antigravity_sync_apply(
    root: Path,
    config_dir: Path,
    profiles_root: Path,
    skills_target: Path,
    global_target: Path,
    backup_root: Path,
) -> Path | None:
    errors = check_repo(root)
    if errors:
        raise CheckError("repository check failed:\n" + "\n".join(errors))
    status = antigravity_sync_status(
        root, config_dir, profiles_root, skills_target, global_target, backup_root=backup_root,
    )
    if status.conflicts:
        raise CheckError("Antigravity sync conflict: " + "; ".join(status.conflicts))
    if status.drift:
        raise CheckError("Antigravity runtime drift must be resolved before apply: " + "; ".join(status.drift))
    if status.prerequisites:
        raise CheckError("Antigravity sync prerequisites are not met: " + "; ".join(status.prerequisites))
    if not status.rule_changed and not status.stale_rules and not status.link_changed:
        return None

    skills_target = _absolute_path(skills_target)
    backup_root = _absolute_path(backup_root)
    body, _ = antigravity_instructions(root)
    desired = _antigravity_managed_content(body)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    backup = backup_root / stamp
    backup.mkdir(parents=True, exist_ok=False)
    rule_target = status.rule_target
    rule_existed = rule_target.is_file()
    link = status.skills_link
    if status.rule_changed and rule_existed:
        shutil.copy2(rule_target, backup / "GEMINI.md")
    stale_snapshot: list[dict[str, str]] = []
    for index, stale in enumerate(status.stale_rules):
        backup_name = f"stale-{index}.md"
        shutil.copy2(stale, backup / backup_name)
        stale_snapshot.append({
            "target": str(stale),
            "hash": file_hash(stale),
            "backup": backup_name,
        })
    write_json(backup / "snapshot.json", {
        "schema": 2,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "rule": {
            "target": str(rule_target),
            "changed": status.rule_changed,
            "existed": rule_existed,
            "hash": file_hash(rule_target) if rule_existed else None,
            "applied_hash": bytes_hash(desired) if status.rule_changed else None,
            "backup": "GEMINI.md" if (status.rule_changed and rule_existed) else None,
        },
        "removed_stale_rules": stale_snapshot,
        "skills_link": str(link),
        "skills_link_state": status.link_state,
        "skills_link_changed": status.link_changed,
        "skills_link_previous": os.readlink(link) if link.is_symlink() else None,
        "shared_skills_target": str(skills_target),
    })
    restores: list[tuple[Path, Path | None]] = []  # (target, previous copy or None when absent)
    placeholder_removed = False
    try:
        if status.rule_changed:
            previous = None
            if rule_existed:
                previous = rule_target.parent / f".{rule_target.name}.previous-{stamp}"
                os.replace(rule_target, previous)
            restores.append((rule_target, previous))
            stage = rule_target.parent / f".{rule_target.name}.stage-{stamp}"
            _atomic_write_bytes(rule_target, desired, stage)
        for stale in status.stale_rules:
            previous = stale.parent / f".{stale.name}.previous-{stamp}"
            os.replace(stale, previous)
            restores.append((stale, previous))
        if status.link_changed:
            link.parent.mkdir(parents=True, exist_ok=True)
            if status.link_state == "placeholder":
                link.rmdir()
                placeholder_removed = True
            link.symlink_to(skills_target, target_is_directory=True)
        _verify_antigravity(root, rule_target, status.stale_rules, link, skills_target, global_target)
    except Exception:
        for target, previous in reversed(restores):
            target.unlink(missing_ok=True)
            if previous is not None and previous.exists():
                os.replace(previous, target)
        if status.link_changed and link.is_symlink():
            link.unlink()
        if placeholder_removed and not link.exists():
            link.mkdir()
        raise
    else:
        for _, previous in restores:
            if previous is not None:
                previous.unlink(missing_ok=True)
        return backup


def _safe_snapshot_backup(backup_dir: Path, name: Any, expected_hash: Any) -> bytes:
    if not isinstance(name, str) or not name or Path(name).name != name:
        raise CheckError(f"invalid backup file name in snapshot: {name!r}")
    if not isinstance(expected_hash, str) or not expected_hash:
        raise CheckError(f"missing backup hash in snapshot for: {name}")
    source = backup_dir / name
    if source.is_symlink() or not source.is_file():
        raise CheckError(f"missing backup file in snapshot: {source}")
    content = source.read_bytes()
    if bytes_hash(content) != expected_hash:
        raise CheckError(f"backup file hash mismatch in snapshot: {source}")
    return content


def antigravity_rollback(backup_dir: Path) -> None:
    backup_dir = _absolute_path(backup_dir)
    snapshot_path = backup_dir / "snapshot.json"
    if not snapshot_path.is_file():
        raise CheckError(f"Antigravity rollback snapshot not found: {snapshot_path}")
    snapshot = read_json(snapshot_path)
    if not isinstance(snapshot, dict) or snapshot.get("schema") != 2:
        raise CheckError(f"Unsupported Antigravity rollback snapshot schema: {snapshot_path}")
    rule = snapshot.get("rule")
    removed_stale = snapshot.get("removed_stale_rules")
    skills_link_raw = snapshot.get("skills_link")
    if (
        not isinstance(rule, dict)
        or not isinstance(rule.get("target"), str)
        or not isinstance(removed_stale, list)
        or not isinstance(skills_link_raw, str)
    ):
        raise CheckError(f"Malformed Antigravity rollback snapshot: {snapshot_path}")

    # (target, content to write or None to unlink, unlink_rule_symlink_first)
    file_actions: list[tuple[Path, bytes | None, bool]] = []
    rule_target = _absolute_path(Path(rule["target"]))
    if rule.get("changed"):
        applied_hash = rule.get("applied_hash")
        if not isinstance(applied_hash, str) or not applied_hash:
            raise CheckError(f"Malformed Antigravity rollback snapshot (missing applied_hash): {snapshot_path}")
        if rule_target.is_symlink() or not rule_target.is_file():
            raise CheckError(f"Antigravity rollback refused: {rule_target} is missing or not a regular file")
        if file_hash(rule_target) != applied_hash:
            raise CheckError(f"Antigravity rollback refused: {rule_target} changed after this sync")
        if rule.get("existed"):
            content = _safe_snapshot_backup(backup_dir, rule.get("backup"), rule.get("hash"))
            file_actions.append((rule_target, content, False))
        else:
            file_actions.append((rule_target, None, False))

    for entry in removed_stale:
        if not isinstance(entry, dict) or not isinstance(entry.get("target"), str):
            raise CheckError(f"Malformed stale-rule entry in snapshot: {snapshot_path}")
        target = _absolute_path(Path(entry["target"]))
        replace_t3_link = False
        if target.is_symlink():
            if _antigravity_symlink_matches(target, rule_target)[0]:
                # T3 Code may have linked <profile>/GEMINI.md to ~/.gemini/GEMINI.md after apply removed a stale file there.
                replace_t3_link = True
            else:
                raise CheckError(f"Antigravity rollback refuses symlink not pointing to {rule_target}: {target}")
        elif target.exists():
            raise CheckError(f"Antigravity rollback refused: {target} already exists after sync")
        content = _safe_snapshot_backup(backup_dir, entry.get("backup"), entry.get("hash"))
        file_actions.append((target, content, replace_t3_link))

    link_changed = bool(snapshot.get("skills_link_changed"))
    link = _absolute_path(Path(skills_link_raw))
    if link_changed:
        shared_target_raw = snapshot.get("shared_skills_target")
        if not isinstance(shared_target_raw, str):
            raise CheckError(f"Malformed Antigravity rollback snapshot (missing shared_skills_target): {snapshot_path}")
        if not link.is_symlink():
            raise CheckError(f"Antigravity rollback refused: skills link {link} is missing or not a symlink")
        if not _antigravity_symlink_matches(link, _absolute_path(Path(shared_target_raw)))[0]:
            raise CheckError(f"Antigravity rollback refused: skills link {link} changed after this sync")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    for target, content, replace_t3_link in file_actions:
        if content is None:
            target.unlink(missing_ok=True)
        else:
            if replace_t3_link and target.is_symlink():
                target.unlink()
            stage = target.parent / f".{target.name}.restore-{stamp}"
            _atomic_write_bytes(target, content, stage)

    if link_changed:
        if link.is_symlink():
            link.unlink()
        previous_state = snapshot.get("skills_link_state")
        previous_link = snapshot.get("skills_link_previous")
        if previous_state == "placeholder":
            link.mkdir(parents=True, exist_ok=True)
        elif isinstance(previous_link, str) and previous_link:
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(previous_link, target_is_directory=True)


def antigravity_doctor(
    root: Path,
    config_dir: Path,
    profiles_root: Path,
    skills_target: Path,
    global_target: Path,
    *,
    backup_root: Path | None = None,
) -> list[str]:
    status = antigravity_sync_status(
        root, config_dir, profiles_root, skills_target, global_target, backup_root=backup_root,
    )
    errors = check_repo(root)
    errors.extend(status.conflicts)
    errors.extend(status.drift)
    errors.extend(status.prerequisites)
    if status.rule_changed:
        errors.append(f"Antigravity rule {status.rule_target} differs from the canonical projection")
    for stale in status.stale_rules:
        errors.append(f"Stale managed Antigravity rule copy must be removed: {stale}")
    errors.extend(status.profile_link_issues)
    if status.link_state in {"missing", "placeholder"}:
        errors.append(f"Antigravity skills link {status.skills_link} is missing")
    return sorted(set(errors))


def _claude_manifest(target: Path) -> tuple[dict[str, Any] | None, list[str]]:
    if not target.exists():
        return None, []
    if target.is_symlink():
        return None, ["Claude runtime target is a symlink"]
    if not target.is_dir():
        return None, ["Claude runtime target is not a directory"]
    if not any(target.iterdir()):
        return None, []
    marker_path = target / MARKER
    if not marker_path.is_file():
        return None, ["Claude runtime is unmarked"]
    try:
        marker = read_json(marker_path)
    except CheckError as exc:
        return None, [f"invalid Claude runtime marker: {exc}"]
    if not isinstance(marker, dict) or marker.get("schema") != MARKER_SCHEMA or marker.get("repository") != "elias-agent-skills" or marker.get("provider") != "claude-code":
        return None, ["Claude runtime marker is invalid"]
    files = marker.get("files")
    managed_ids = marker.get("active_skill_ids")
    if not isinstance(files, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
        return None, ["Claude runtime marker file manifest is invalid"]
    if not isinstance(managed_ids, list) or not all(isinstance(value, str) and SKILL_ID_RE.fullmatch(value) for value in managed_ids) or len(set(managed_ids)) != len(managed_ids):
        return None, ["Claude runtime marker skill list is invalid"]
    recorded_target = marker.get("runtime_target")
    if not isinstance(recorded_target, str) or Path(recorded_target).resolve(strict=False) != target.resolve(strict=False):
        return None, ["Claude runtime marker target does not match the configured path"]
    errors: list[str] = []
    for relative, expected in files.items():
        if not _safe_relative_source_path(relative):
            errors.append("Claude runtime marker contains an unsafe path")
            continue
        path = target / relative
        if not path.is_file() or file_hash(path) != expected:
            errors.append(f"Claude runtime drift: {relative}")
    actual = _runtime_hashes(target)
    if set(actual) != set(files):
        errors.append("Claude runtime drift: installed files differ from its manifest")
    extra_directories = sorted(_claude_runtime_directories(target) - _claude_expected_directories(files))
    errors.extend(f"Claude runtime drift: unexpected directory {relative}" for relative in extra_directories)
    for path in target.rglob("*"):
        if path.is_symlink():
            errors.append(f"Claude runtime drift: unexpected symlink {path.relative_to(target).as_posix()}")
    if errors:
        return marker, sorted(set(errors))
    return marker, []


def _claude_link_target(path: Path) -> Path | None:
    if not path.is_symlink():
        return None
    return (path.parent / path.readlink()).resolve(strict=False)


def _claude_runtime_directories(target: Path) -> set[str]:
    ignored = {".git", "__pycache__", ".pytest_cache", ".DS_Store"}
    if not target.is_dir():
        return set()
    return {
        path.relative_to(target).as_posix()
        for path in target.rglob("*")
        if path.is_dir() and not path.is_symlink()
        and not any(part in ignored for part in path.relative_to(target).parts)
    }


def _claude_expected_directories(files: dict[str, Any]) -> set[str]:
    result: set[str] = set()
    for relative in files:
        parent = PurePosixPath(relative).parent
        while parent != PurePosixPath("."):
            result.add(parent.as_posix())
            parent = parent.parent
    return result


def _valid_codex_legacy_link(root: Path, codex_target: Path, skill_id: str, link: Path) -> bool:
    marker_path = codex_target / MARKER
    if codex_target.is_symlink() or not marker_path.is_file() or not link.is_symlink():
        return False
    try:
        marker = read_json(marker_path)
    except CheckError:
        return False
    if not isinstance(marker, dict) or marker.get("schema") != MARKER_SCHEMA or marker.get("repository") != "elias-agent-skills":
        return False
    files = marker.get("files")
    if not isinstance(files, dict) or f"{skill_id}/SKILL.md" not in files:
        return False
    expected = {key: value for key, value in files.items() if PurePosixPath(key).parts[0] not in external_skill_ids(root)}
    if managed_runtime_hashes(root, codex_target) != expected:
        return False
    return _claude_link_target(link) == (codex_target / skill_id).resolve(strict=False)


def claude_sync_status(
    root: Path,
    skills_target: Path,
    runtime_target: Path,
    rules_target: Path,
    global_target: Path,
    codex_skills_target: Path,
    *,
    backup_root: Path | None = None,
    global_link: Path | None = None,
    plugin_settings: Path | None = None,
) -> ClaudeSyncStatus:
    skills_target = _absolute_claude_path(skills_target)
    runtime_target = _absolute_claude_path(runtime_target)
    rules_target = _absolute_claude_path(rules_target)
    global_target = _absolute_claude_path(global_target)
    codex_skills_target = _absolute_claude_path(codex_skills_target)
    backup_root = _absolute_claude_path(backup_root) if backup_root else None
    desired_content, routing = claude_installed_projection(root)
    desired = {relative: _claude_hash_bytes(content) for relative, content in desired_content.items()}
    current = _runtime_hashes(runtime_target)
    marker, runtime_errors = _claude_manifest(runtime_target)
    adds = sorted(set(desired) - set(current))
    removes = sorted(set(current) - set(desired))
    changes = sorted(path for path in set(desired) & set(current) if desired[path] != current[path])
    conflicts: list[str] = []
    prerequisites: list[str] = []

    if skills_target.is_symlink() or (skills_target.exists() and not skills_target.is_dir()):
        conflicts.append("Claude skills target must be a real directory")
    if runtime_target.is_symlink() or (runtime_target.exists() and not runtime_target.is_dir()):
        conflicts.append("Claude runtime target must be a real directory")
    if rules_target.is_symlink() or (rules_target.exists() and not rules_target.is_file()):
        conflicts.append("Claude rules target must be a regular file")
    targets = (
        ("Claude skills", skills_target),
        ("Claude runtime", runtime_target),
        ("Claude rules", rules_target),
        ("Codex skills", codex_skills_target),
        ("global instructions", global_target),
    )
    for index, (left_name, left_path) in enumerate(targets):
        for right_name, right_path in targets[index + 1:]:
            if _claude_paths_overlap(left_path, right_path):
                conflicts.append(f"{left_name} and {right_name} targets must be separate")
    if backup_root and (backup_root.is_symlink() or (backup_root.exists() and not backup_root.is_dir())):
        conflicts.append("Claude backup path must be a real directory")
    if backup_root and any(_claude_paths_overlap(backup_root, target) for _, target in targets):
        conflicts.append("Claude backup directory must be separate from managed targets")

    previous_ids = set(marker.get("active_skill_ids", [])) if marker else set()
    previous_runtime = runtime_target
    desired_ids = {relative.split("/", 1)[0] for relative in desired}
    link_adds: list[str] = []
    link_changes: list[str] = []
    link_removes: list[str] = []
    if not skills_target.is_symlink() and (not skills_target.exists() or skills_target.is_dir()):
        for skill_id in sorted(desired_ids):
            path = skills_target / skill_id
            if not path.exists() and not path.is_symlink():
                link_adds.append(skill_id)
                continue
            actual_target = _claude_link_target(path)
            expected_target = (runtime_target / skill_id).resolve(strict=False)
            if actual_target == expected_target:
                if skill_id not in previous_ids:
                    conflicts.append(f"Claude skill link is not recorded as managed: {skill_id}")
                continue
            old_target = (previous_runtime / skill_id).resolve(strict=False)
            if skill_id in previous_ids and actual_target == old_target:
                if expected_target != old_target:
                    link_changes.append(skill_id)
                continue
            if _valid_codex_legacy_link(root, codex_skills_target, skill_id, path):
                link_changes.append(skill_id)
                continue
            conflicts.append(f"Claude skill path already exists and is not a recognized managed or Codex legacy link: {skill_id}")
        for skill_id in sorted(previous_ids - desired_ids):
            path = skills_target / skill_id
            if not path.exists() and not path.is_symlink():
                continue
            actual_target = _claude_link_target(path)
            if actual_target == (previous_runtime / skill_id).resolve(strict=False):
                link_removes.append(skill_id)
            else:
                conflicts.append(f"previously managed Claude skill link changed and will not be removed: {skill_id}")

    rule_content = _claude_rules(_job_routes(root), routing)
    managed_rule = bool(marker and marker.get("rules_target") == str(rules_target))
    if marker and marker.get("rules_target") != str(rules_target):
        conflicts.append("Claude runtime manifest names a different managed rules path")
    rule_hash = file_hash(rules_target) if rules_target.is_file() and not rules_target.is_symlink() else None
    if rules_target.exists() and not managed_rule:
        conflicts.append("Claude rules target already exists and is not owned by this sync")
    elif managed_rule:
        expected_rule_hash = marker.get("rules_hash")
        if not isinstance(expected_rule_hash, str) or rule_hash != expected_rule_hash:
            runtime_errors.append("Claude rule file drift: managed rules file was edited or removed")
    rule_changed = rule_hash != _claude_hash_text(rule_content)

    if link_removes:
        # Removing the old skill links is safe only once the plugin replaces them.
        if plugin_settings is None:
            prerequisites.append("removing the earlier skill links needs the Claude settings path, to check the ekit plugin is enabled")
        else:
            prerequisites.extend(claude_plugin_settings_errors(_absolute_claude_path(plugin_settings)))
    if global_target.is_symlink() or not global_target.is_file():
        prerequisites.append("global AGENTS.md must be synced before Claude Code")
    elif file_hash(global_target) != file_hash(root / "config" / "AGENTS.md"):
        prerequisites.append("global AGENTS.md must be synced before Claude Code")

    global_link_changed = False
    if global_link is not None:
        global_link = _absolute_claude_path(global_link)
        if _claude_link_target(global_link) != global_target.resolve(strict=False):
            if global_link.exists() or global_link.is_symlink():
                conflicts.append("Claude global CLAUDE.md exists and is not a link to the global AGENTS.md; move it aside first")
            else:
                global_link_changed = True

    return ClaudeSyncStatus(
        adds, changes, removes, sorted(set(runtime_errors)),
        sorted(link_adds), sorted(link_changes), sorted(link_removes), rule_changed,
        sorted(set(conflicts)), sorted(set(prerequisites)), routing["supporting_only"],
        global_link_changed,
    )


def _verify_claude_runtime(
    root: Path,
    skills_target: Path,
    runtime_target: Path,
    rules_target: Path,
    global_target: Path,
    global_link: Path | None = None,
) -> None:
    expected_content, routing = claude_installed_projection(root)
    expected = {relative: _claude_hash_bytes(content) for relative, content in expected_content.items()}
    actual = _runtime_hashes(runtime_target)
    if actual != expected:
        raise CheckError("installed Claude runtime verification failed")
    expected_rules = _claude_hash_text(_claude_rules(_job_routes(root), routing))
    if not rules_target.is_file() or file_hash(rules_target) != expected_rules:
        raise CheckError("installed Claude rules verification failed")
    marker = read_json(runtime_target / MARKER)
    if marker.get("provider") != "claude-code" or marker.get("files") != expected or marker.get("rules_hash") != expected_rules:
        raise CheckError("installed Claude runtime marker verification failed")
    for skill_id in sorted({path.split("/", 1)[0] for path in expected}):
        path = skills_target / skill_id
        if _claude_link_target(path) != (runtime_target / skill_id).resolve(strict=False):
            raise CheckError(f"installed Claude skill link verification failed: {skill_id}")
    if global_link is not None and _claude_link_target(global_link) != global_target.resolve(strict=False):
        raise CheckError("installed Claude global CLAUDE.md link verification failed")


def claude_sync_apply(
    root: Path,
    skills_target: Path,
    runtime_target: Path,
    rules_target: Path,
    global_target: Path,
    codex_skills_target: Path,
    backup_root: Path,
    global_link: Path | None = None,
    plugin_settings: Path | None = None,
) -> Path | None:
    skills_target = _absolute_claude_path(skills_target)
    runtime_target = _absolute_claude_path(runtime_target)
    rules_target = _absolute_claude_path(rules_target)
    global_target = _absolute_claude_path(global_target)
    codex_skills_target = _absolute_claude_path(codex_skills_target)
    backup_root = _absolute_claude_path(backup_root)
    errors = check_repo(root)
    if errors:
        raise CheckError("repository check failed:\n" + "\n".join(errors))
    global_link = _absolute_claude_path(global_link) if global_link else None
    status = claude_sync_status(
        root, skills_target, runtime_target, rules_target, global_target, codex_skills_target,
        backup_root=backup_root, global_link=global_link, plugin_settings=plugin_settings,
    )
    if status.drift:
        raise CheckError("Claude runtime drift must be resolved before apply: " + "; ".join(status.drift))
    if status.conflicts:
        raise CheckError("Claude sync conflict: " + "; ".join(status.conflicts))
    if status.prerequisites:
        raise CheckError("Claude sync prerequisites are not met: " + "; ".join(status.prerequisites))
    changed = bool(status.adds or status.changes or status.removes or status.skill_links_adds or status.skill_links_changes or status.skill_links_removes or status.rule_changed or status.global_link_changed)
    if not changed:
        return None

    desired_content, routing = claude_installed_projection(root)
    rules_content = _claude_rules(_job_routes(root), routing)
    touched_links = sorted(set(status.skill_links_adds + status.skill_links_changes + status.skill_links_removes))
    original_links = {
        skill_id: os.readlink(skills_target / skill_id) if (skills_target / skill_id).is_symlink() else None
        for skill_id in touched_links
    }
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    if backup_root.is_symlink():
        raise CheckError("refusing a symlinked Claude backup directory")
    backup_root.mkdir(parents=True, exist_ok=True)
    backup = backup_root / stamp
    backup.mkdir(parents=True, exist_ok=False)
    had_runtime, had_rules = runtime_target.exists(), rules_target.exists()
    write_json(backup / "snapshot.json", {
        "schema": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "provider": "claude-code",
        "runtime_existed": had_runtime,
        "rules_existed": had_rules,
        "skill_links": original_links,
    })
    if had_runtime:
        shutil.copytree(runtime_target, backup / "runtime", copy_function=shutil.copy2, symlinks=True)
    if had_rules:
        shutil.copy2(rules_target, backup / "rules.md")

    skills_target.parent.mkdir(parents=True, exist_ok=True)
    skills_target.mkdir(parents=True, exist_ok=True)
    runtime_target.parent.mkdir(parents=True, exist_ok=True)
    rules_target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f".{runtime_target.name}.stage-", dir=runtime_target.parent))
    rules_stage = rules_target.parent / f".{rules_target.name}.stage-{stamp}"
    old_runtime = runtime_target.parent / f".{runtime_target.name}.previous-{stamp}"
    runtime_installed = rules_installed = global_link_installed = False
    links_touched: set[str] = set()
    try:
        source_projection = active_projection(root)
        for relative, content in desired_content.items():
            destination = stage / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_projection[relative], destination)
            if destination.read_bytes() != content:
                destination.write_bytes(content)
        manifest = {relative: _claude_hash_bytes(content) for relative, content in sorted(desired_content.items())}
        source_commit = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False).stdout.strip()
        write_json(stage / MARKER, {
            "schema": MARKER_SCHEMA,
            "repository": "elias-agent-skills",
            "provider": "claude-code",
            "source_commit": source_commit,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "runtime_target": str(runtime_target),
            "files": manifest,
            "active_skill_ids": sorted({path.split("/", 1)[0] for path in manifest}),
            "routing": routing,
            "rules_target": str(rules_target),
            "rules_hash": _claude_hash_text(rules_content),
            "global_agents_hash": file_hash(global_target),
        })
        rules_stage.write_text(rules_content, encoding="utf-8")
        if had_runtime:
            os.replace(runtime_target, old_runtime)
        os.replace(stage, runtime_target)
        runtime_installed = True
        os.replace(rules_stage, rules_target)
        rules_installed = True

        desired_ids = sorted({path.split("/", 1)[0] for path in manifest})
        for skill_id in desired_ids:
            if skill_id not in status.skill_links_adds and skill_id not in status.skill_links_changes:
                continue
            path = skills_target / skill_id
            temporary_link = skills_target / f".{skill_id}.stage-{stamp}"
            temporary_link.symlink_to(runtime_target / skill_id)
            links_touched.add(skill_id)
            try:
                os.replace(temporary_link, path)
            finally:
                temporary_link.unlink(missing_ok=True)
        for skill_id in status.skill_links_removes:
            path = skills_target / skill_id
            if path.is_symlink():
                path.unlink()
            links_touched.add(skill_id)
        if status.global_link_changed and global_link is not None:
            global_link.parent.mkdir(parents=True, exist_ok=True)
            global_link.symlink_to(global_target)
            global_link_installed = True
        _verify_claude_runtime(root, skills_target, runtime_target, rules_target, global_target, global_link)
    except Exception:
        if global_link_installed and global_link is not None and global_link.is_symlink():
            global_link.unlink()
        for skill_id in links_touched:
            path = skills_target / skill_id
            if path.is_symlink():
                path.unlink()
            old_target = original_links.get(skill_id)
            if old_target is not None:
                path.symlink_to(old_target)
        if rules_installed and rules_target.exists():
            if had_rules and (backup / "rules.md").is_file():
                shutil.copy2(backup / "rules.md", rules_target)
            else:
                rules_target.unlink()
        if runtime_installed and runtime_target.exists():
            shutil.rmtree(runtime_target)
        if old_runtime.exists():
            os.replace(old_runtime, runtime_target)
        shutil.rmtree(stage, ignore_errors=True)
        rules_stage.unlink(missing_ok=True)
        raise
    else:
        if old_runtime.exists():
            shutil.rmtree(old_runtime)
        return backup


def claude_doctor(
    root: Path,
    skills_target: Path,
    runtime_target: Path,
    rules_target: Path,
    global_target: Path,
    codex_skills_target: Path,
    *,
    backup_root: Path | None = None,
    global_link: Path | None = None,
) -> list[str]:
    status = claude_sync_status(
        root, skills_target, runtime_target, rules_target, global_target, codex_skills_target,
        backup_root=backup_root, global_link=global_link,
    )
    errors = [*status.drift, *status.conflicts, *status.prerequisites]
    if status.adds or status.changes or status.removes:
        errors.append("Claude runtime differs from canonical active skills")
    if status.skill_links_adds or status.skill_links_changes or status.skill_links_removes:
        errors.append("Claude skill links differ from the managed runtime")
    if status.rule_changed:
        errors.append("Claude routing rules differ from canonical invocation metadata")
    if status.global_link_changed:
        errors.append("Claude global CLAUDE.md link is missing")
    if not status.skill_links_removes:
        doubles = sorted(
            skill_id for skill_id in {relative.split("/", 1)[0] for relative in active_projection(root)}
            if os.path.lexists(_absolute_claude_path(skills_target) / skill_id)
        )
        if doubles:
            errors.append(f"these skills also load from {skills_target}, so they load twice beside the ekit plugin: {', '.join(doubles)}")
    return sorted(set(errors))


@dataclass(frozen=True)
class SourceUpdate:
    repository: str
    ref: str
    path: str
    status: str
    detail: str
    pinned_digest: str | None = None
    head_digest: str | None = None


def _git(args: Sequence[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)


def _fetch_object(repository: str, revision: str, destination: str, bare: Path) -> str | None:
    result = _git(["fetch", "--quiet", "--depth=1", repository, f"{revision}:refs/check/{destination}"], cwd=bare)
    return None if result.returncode else f"refs/check/{destination}"


def inspect_source_update(source: dict[str, Any]) -> SourceUpdate:
    repository, ref, path = source["repository"], source["ref"], source["path"]
    if not COMMIT_RE.fullmatch(ref):
        return SourceUpdate(repository, ref, path, "unavailable", "source uses a version snapshot rather than a Git commit")
    remote = _git(["ls-remote", repository, "HEAD"])
    if remote.returncode or not remote.stdout.split():
        return SourceUpdate(repository, ref, path, "unavailable", remote.stderr.strip() or "remote HEAD unavailable")
    head = remote.stdout.split()[0]
    with tempfile.TemporaryDirectory(prefix="agent-skills-source-") as temporary:
        bare = Path(temporary)
        initialized = _git(["init", "--bare", "--quiet", str(bare)])
        if initialized.returncode:
            return SourceUpdate(repository, ref, path, "unavailable", initialized.stderr.strip())
        pinned_ref = _fetch_object(repository, ref, "pinned", bare)
        head_ref = _fetch_object(repository, head, "head", bare)
        if not pinned_ref or not head_ref:
            return SourceUpdate(repository, ref, path, "unavailable", "could not fetch the pinned commit and current HEAD")
        pinned_spec = f"{pinned_ref}^{{tree}}" if path == "." else f"{pinned_ref}:{path}"
        head_spec = f"{head_ref}^{{tree}}" if path == "." else f"{head_ref}:{path}"
        pinned = _git(["rev-parse", pinned_spec], cwd=bare)
        current = _git(["rev-parse", head_spec], cwd=bare)
        if pinned.returncode:
            return SourceUpdate(repository, ref, path, "invalid", "recorded path does not exist at the pinned commit")
        pinned_oid = pinned.stdout.strip(); kind = _git(["cat-file", "-t", pinned_oid], cwd=bare).stdout.strip()
        pinned_digest = f"git-{kind}:{pinned_oid}"
        recorded = source.get("digest", "")
        if recorded.startswith(("git-tree:", "git-blob:")) and recorded != pinned_digest:
            return SourceUpdate(repository, ref, path, "invalid", f"recorded digest disagrees with pinned path ({pinned_digest})", pinned_digest)
        if current.returncode:
            return SourceUpdate(repository, ref, path, "review available", "recorded path was removed from current HEAD", pinned_digest)
        head_oid = current.stdout.strip(); head_kind = _git(["cat-file", "-t", head_oid], cwd=bare).stdout.strip()
        head_digest = f"git-{head_kind}:{head_oid}"
        state = "unchanged" if head_digest == pinned_digest else "review available"
        return SourceUpdate(repository, ref, path, state, "exact source path object compared", pinned_digest, head_digest)


def _inspect_source_group(repository: str, sources: list[dict[str, Any]]) -> list[SourceUpdate]:
    """Fetch each repository revision once, then compare all of its recorded paths."""
    results: list[SourceUpdate] = []
    git_sources = [source for source in sources if COMMIT_RE.fullmatch(source["ref"])]
    for source in sources:
        if source not in git_sources:
            results.append(SourceUpdate(
                repository, source["ref"], source["path"], "unavailable",
                "source uses a version snapshot rather than a Git commit",
            ))
    if not git_sources:
        return results
    remote = _git(["ls-remote", repository, "HEAD"])
    if remote.returncode or not remote.stdout.split():
        detail = remote.stderr.strip() or "remote HEAD unavailable"
        return results + [SourceUpdate(repository, source["ref"], source["path"], "unavailable", detail) for source in git_sources]
    head = remote.stdout.split()[0]
    with tempfile.TemporaryDirectory(prefix="agent-skills-source-") as temporary:
        bare = Path(temporary)
        initialized = _git(["init", "--bare", "--quiet", str(bare)])
        if initialized.returncode:
            return results + [SourceUpdate(repository, source["ref"], source["path"], "unavailable", initialized.stderr.strip()) for source in git_sources]
        head_ref = _fetch_object(repository, head, "head", bare)
        pinned_refs = {
            ref: _fetch_object(repository, ref, f"pinned-{index}", bare)
            for index, ref in enumerate(sorted({source["ref"] for source in git_sources}))
        }
        for source in git_sources:
            ref, path = source["ref"], source["path"]
            pinned_ref = pinned_refs[ref]
            if not head_ref or not pinned_ref:
                results.append(SourceUpdate(repository, ref, path, "unavailable", "could not fetch the pinned commit and current HEAD")); continue
            pinned_spec = f"{pinned_ref}^{{tree}}" if path == "." else f"{pinned_ref}:{path}"
            head_spec = f"{head_ref}^{{tree}}" if path == "." else f"{head_ref}:{path}"
            pinned = _git(["rev-parse", pinned_spec], cwd=bare)
            current = _git(["rev-parse", head_spec], cwd=bare)
            if pinned.returncode:
                results.append(SourceUpdate(repository, ref, path, "invalid", "recorded path does not exist at the pinned commit")); continue
            pinned_oid = pinned.stdout.strip(); kind = _git(["cat-file", "-t", pinned_oid], cwd=bare).stdout.strip()
            pinned_digest = f"git-{kind}:{pinned_oid}"
            recorded = source.get("digest", "")
            if recorded.startswith(("git-tree:", "git-blob:")) and recorded != pinned_digest:
                results.append(SourceUpdate(repository, ref, path, "invalid", f"recorded digest disagrees with pinned path ({pinned_digest})", pinned_digest)); continue
            if current.returncode:
                results.append(SourceUpdate(repository, ref, path, "review available", "recorded path was removed from current HEAD", pinned_digest)); continue
            head_oid = current.stdout.strip(); head_kind = _git(["cat-file", "-t", head_oid], cwd=bare).stdout.strip()
            head_digest = f"git-{head_kind}:{head_oid}"
            state = "unchanged" if head_digest == pinned_digest else "review available"
            results.append(SourceUpdate(repository, ref, path, state, "exact source path object compared", pinned_digest, head_digest))
    return results


def source_updates(root: Path = ROOT) -> list[SourceUpdate]:
    unique: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for item in discover(root):
        metadata = read_json(item["path"] / "metadata.json")
        for source in metadata.get("sources", []):
            unique[(source["repository"], source["ref"], source["path"], source["digest"])] = source
    grouped: dict[str, list[dict[str, Any]]] = {}
    for source in unique.values():
        grouped.setdefault(source["repository"], []).append(source)
    results: list[SourceUpdate] = []
    for repository, sources in sorted(grouped.items()):
        results.extend(_inspect_source_group(repository, sources))
    return results


def doctor(root: Path, target: Path, global_target: Path, *, probe_tools: bool = True) -> list[str]:
    errors = check_repo(root)
    status = sync_status(root, target, global_target)
    errors.extend(f"runtime drift: {item}" for item in status.drift)
    if status.global_drift: errors.append("global AGENTS.md was edited after the last sync")
    desired, actual = desired_hashes(root), managed_runtime_hashes(root, target)
    for relative in sorted(set(desired) | set(actual)):
        if desired.get(relative) != actual.get(relative): errors.append(f"runtime mismatch: {relative}")
    if not global_target.is_file() or file_hash(global_target) != file_hash(root / "config" / "AGENTS.md"):
        errors.append("global AGENTS.md differs from canonical source")
    if probe_tools:
        tools = read_json(root / "config" / "tools.json")
        bundles = discover(root)
        active_tools = {tool for item in bundles if item["lifecycle"] == "skills" for tool in read_json(item["path"] / "metadata.json").get("dependencies", {}).get("tools", [])}
        inactive_tools = {tool for item in bundles if item["lifecycle"] != "skills" for tool in read_json(item["path"] / "metadata.json").get("dependencies", {}).get("tools", [])}
        for name, definition in tools.items():
            if name in inactive_tools and name not in active_tools: continue
            if definition.get("kind") != "executable": continue
            probe = definition.get("probe", [])
            if not isinstance(probe, list) or not probe or not all(isinstance(v, str) for v in probe): errors.append(f"invalid executable probe for {name}")
            elif shutil.which(probe[0]) is None: errors.append(f"missing executable tool {name}: {probe[0]}")
    return sorted(set(errors))


def command_check(args: argparse.Namespace) -> int:
    errors = check_repo(ROOT)
    if args.list:
        for item in discover(ROOT):
            metadata = read_json(item["path"] / "metadata.json")
            print(f"{item['lifecycle']:<10} {item['group']:<28} {item['id']:<28} {','.join(metadata['invocation'])}")
    if errors:
        print("Check failed:", file=sys.stderr)
        for error in errors: print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Check passed: {len(discover(ROOT))} owned bundle(s).")
    parts = always_loaded(ROOT)
    total = sum(parts.values())
    print(f"Every cloud thread loads {total:,} characters, about {estimated_tokens(total):,} tokens: " + ", ".join(f"{name} {size:,}" for name, size in parts.items()) + ".")
    return 0


def command_catalog(args: argparse.Namespace) -> int:
    try:
        if args.apply:
            updated = catalog_apply(ROOT)
            if not updated:
                print("Already current; no files changed.")
            else:
                for path in updated:
                    print(f"Updated: {path.relative_to(ROOT).as_posix()}")
            return 0
        plan = catalog_plan(ROOT)
        for path, (current, desired) in plan.items():
            relative = path.relative_to(ROOT).as_posix()
            changed = current != desired
            print(f"{relative}: {'change' if changed else 'unchanged'}")
            if changed:
                diff = difflib.unified_diff(
                    current.splitlines(keepends=True),
                    desired.splitlines(keepends=True),
                    fromfile=f"a/{relative}",
                    tofile=f"b/{relative}",
                )
                sys.stdout.writelines(diff)
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


def command_sync(args: argparse.Namespace) -> int:
    try:
        config = runtime_config(ROOT)
        target = Path(args.target).expanduser() if args.target else config["skills"]
        global_target = Path(args.global_target).expanduser() if args.global_target else config["global_agents"]
        backup_root = Path(args.backup_root).expanduser() if args.backup_root else config["backups"]
        errors = check_repo(ROOT)
        if errors: raise CheckError("repository check failed:\n" + "\n".join(errors))
        status = sync_status(ROOT, target, global_target)
        print(f"Target: {target}")
        for label, values in (("add", status.adds), ("change", status.changes), ("remove", status.removes), ("drift", status.drift)):
            print(f"{label}: {len(values)}")
            for value in values: print(f"  {value}")
        print(f"global AGENTS.md: {'change' if status.global_changed else 'unchanged'}")
        if status.global_drift: print("global drift: edited after the last managed sync")
        if not args.apply: return 0
        backup = sync_apply(ROOT, target, global_target, backup_root, adopt_unmanaged=args.adopt_unmanaged)
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr); return 1
    print(f"Applied. Rollback snapshot: {backup}"); return 0


def command_claude_plugin(args: argparse.Namespace) -> int:
    try:
        plan = claude_plugin_apply(ROOT) if args.apply else claude_plugin_plan(ROOT)
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    for relative, action in plan.items():
        print(f"{action}: {relative}")
    verb = "Updated" if args.apply else "Would update"
    print(f"{verb} {len(plan)} file(s) in {CLAUDE_PLUGIN_DIR / 'skills'}." if plan else "The ekit plugin's skills are current.")
    return 0


def command_claude_sync(args: argparse.Namespace) -> int:
    try:
        config = claude_runtime_config(ROOT)
        skills_target = Path(args.skills_target).expanduser() if args.skills_target else config["claude_skills"]
        runtime_target = Path(args.runtime_target).expanduser() if args.runtime_target else config["claude_runtime"]
        rules_target = Path(args.rules_target).expanduser() if args.rules_target else config["claude_rules"]
        global_target = Path(args.global_target).expanduser() if args.global_target else config["global_agents"]
        codex_skills_target = Path(args.codex_skills_target).expanduser() if args.codex_skills_target else config["skills"]
        backup_root = Path(args.backup_root).expanduser() if args.backup_root else config["claude_backups"]
        errors = check_repo(ROOT)
        if errors:
            raise CheckError("repository check failed:\n" + "\n".join(errors))
        global_link = config.get("claude_global")
        status = claude_sync_status(
            ROOT, skills_target, runtime_target, rules_target, global_target,
            codex_skills_target, backup_root=backup_root, global_link=global_link,
            plugin_settings=config.get("claude_settings"),
        )
        print(f"Claude skills: {skills_target}")
        print(f"Claude generated runtime: {runtime_target}")
        for label, values in (("runtime add", status.adds), ("runtime change", status.changes), ("runtime remove", status.removes), ("runtime drift", status.drift)):
            print(f"{label}: {len(values)}")
            for value in values:
                print(f"  {value}")
        for label, values in (("skill link add", status.skill_links_adds), ("skill link replace", status.skill_links_changes), ("managed skill link remove", status.skill_links_removes)):
            print(f"{label}: {len(values)}")
            for value in values:
                print(f"  {value}")
        print(f"Claude routing rules: {'change' if status.rule_changed else 'unchanged'} ({rules_target})")
        if global_link is not None:
            link_state = "add" if status.global_link_changed else "conflict" if any("CLAUDE.md" in item for item in status.conflicts) else "unchanged"
            print(f"Claude global CLAUDE.md link: {link_state} ({global_link} -> {global_target})")
        print(f"supporting-only limitation: Claude does not natively enforce this invocation class ({len(status.unsupported)} skill(s)); the elias-mods plugin guard warns when loaded, and refuses only with skill_guard_refuse")
        for value in status.unsupported:
            print(f"  {value}")
        for label, values in (("conflict", status.conflicts), ("prerequisite", status.prerequisites)):
            print(f"{label}: {len(values)}")
            for value in values:
                print(f"  {value}")
        if not args.apply:
            return 1 if status.drift or status.conflicts or status.prerequisites else 0
        backup = claude_sync_apply(
            ROOT, skills_target, runtime_target, rules_target, global_target,
            codex_skills_target, backup_root, global_link, config.get("claude_settings"),
        )
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if backup is None:
        print("Claude runtime is already in sync.")
    else:
        print(f"Applied. Rollback snapshot: {backup}")
    return 0


def _print_skill_routing(status: OpenCodeSyncStatus) -> None:
    print(f"OpenCode version: {status.version if status.version is not None else 'not detected'}")
    print(f"Routing: {len(status.routing['automatic'])} automatic, {len(status.routing['supporting_only'])} supporting-only, {len(status.routing['explicit'])} user-requested")
    print("User-requested skills remain model-loadable; descriptions and managed instructions guide request recognition.")
    for name, values in (
        ("Automatic", status.routing["automatic"]),
        ("Supporting-only", status.routing["supporting_only"]),
        ("User-requested", status.routing["explicit"]),
    ):
        print(f"{name} skills: {', '.join(values) if values else '(none)'}")
    for limitation in status.limitations:
        print(f"Routing limitation: {limitation}")


def command_opencode_sync(args: argparse.Namespace) -> int:
    try:
        config = opencode_runtime_config(ROOT)
        agents_target = Path(args.agents_target).expanduser() if args.agents_target else config["opencode_agents"]
        skills_target = Path(args.skills_target).expanduser() if args.skills_target else config["skills"]
        global_target = Path(args.global_target).expanduser() if args.global_target else config["global_agents"]
        backup_root = Path(args.backup_root).expanduser() if args.backup_root else config["opencode_backups"]
        status = opencode_sync_status(
            ROOT, agents_target, skills_target, global_target, backup_root=backup_root,
        )
        print(f"OpenCode global instructions: {agents_target} ({'change' if status.changed else 'unchanged'})")
        print(f"Shared skill path: {skills_target} (no duplicate catalog)")
        for heading, values in (("drift", status.drift), ("conflict", status.conflicts), ("prerequisite", status.prerequisites)):
            print(f"{heading}: {len(values)}")
            for value in values:
                print(f"  {value}")
        _print_skill_routing(status)
        if not args.apply:
            return 1 if status.drift or status.conflicts or status.prerequisites else 0
        backup = opencode_sync_apply(
            ROOT, agents_target, skills_target, global_target, backup_root,
        )
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if backup is None:
        print("Already current; no files changed.")
    else:
        print(f"Applied. Rollback snapshot: {backup}")
    return 0



def _antigravity_paths(args: argparse.Namespace | None = None) -> tuple[Path, Path, Path, Path, Path]:
    config = antigravity_runtime_config(ROOT)
    def pick(name: str, key: str) -> Path:
        value = getattr(args, name, None) if args is not None else None
        return Path(value).expanduser() if value else config[key]
    return (
        pick("config_dir", "antigravity_config"),
        pick("profiles_root", "t3_antigravity_profiles"),
        pick("skills_target", "skills"),
        pick("global_target", "global_agents"),
        pick("backup_root", "antigravity_backups"),
    )


def _print_antigravity_status(status: AntigravitySyncStatus) -> None:
    action = "unchanged" if not status.rule_changed else ("replace" if status.rule_target.exists() else "create")
    print(f"Antigravity rule: {status.rule_target} ({action})")
    for stale in status.stale_rules:
        print(f"Stale managed rule: {stale} (back up and remove)")
    link_action = {
        "current": "unchanged",
        "missing": "create link",
        "placeholder": "remove empty placeholder folder, then create link",
        "drift": "blocked: points elsewhere",
        "conflict": "blocked: existing path is not a link",
    }[status.link_state]
    print(f"Skills link: {status.skills_link} -> shared runtime ({link_action}; no duplicate catalog)")
    for heading, values in (
        ("drift", status.drift),
        ("conflict", status.conflicts),
        ("prerequisite", status.prerequisites),
        ("profile link", status.profile_link_issues),
    ):
        print(f"{heading}: {len(values)}")
        for value in values:
            print(f"  {value}")
    print(f"Routing: {len(status.routing['automatic'])} automatic, {len(status.routing['supporting_only'])} supporting-only, {len(status.routing['explicit'])} user-requested")
    for limitation in status.limitations:
        print(f"Limitation: {limitation}")


def command_antigravity_sync(args: argparse.Namespace) -> int:
    try:
        if args.rollback and args.apply:
            raise CheckError("--apply and --rollback cannot be combined")
        if args.rollback:
            snapshot_dir = Path(args.rollback).expanduser()
            antigravity_rollback(snapshot_dir)
            print(f"Restored from rollback snapshot: {_absolute_path(snapshot_dir)}")
            return 0
        config_dir, profiles_root, skills_target, global_target, backup_root = _antigravity_paths(args)
        status = antigravity_sync_status(
            ROOT, config_dir, profiles_root, skills_target, global_target, backup_root=backup_root,
        )
        _print_antigravity_status(status)
        if not args.apply:
            return 1 if status.drift or status.conflicts or status.prerequisites else 0
        backup = antigravity_sync_apply(
            ROOT, config_dir, profiles_root, skills_target, global_target, backup_root,
        )
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if backup is None:
        print("Already current; no files changed.")
    else:
        print(f"Applied. Rollback snapshot: {backup}")
        if status.profile_link_issues:
            print("Note: start a fresh Antigravity thread in T3 Code (0.1.11+) so T3 links ~/.gemini/GEMINI.md into existing profiles before running antigravity-doctor.")
    return 0


def command_antigravity_doctor(_: argparse.Namespace) -> int:
    status = None
    try:
        config_dir, profiles_root, skills_target, global_target, backup_root = _antigravity_paths()
        status = antigravity_sync_status(
            ROOT, config_dir, profiles_root, skills_target, global_target, backup_root=backup_root,
        )
        errors = antigravity_doctor(
            ROOT, config_dir, profiles_root, skills_target, global_target, backup_root=backup_root,
        )
    except (CheckError, OSError) as exc:
        errors = [str(exc)]
    if status:
        _print_antigravity_status(status)
    if shutil.which("agy") is None:
        print("Live smoke: pending; the Antigravity CLI (agy) is not on PATH. T3 Code may still run its managed runtime.")
    else:
        print("Live smoke: pending; start a fresh Antigravity thread in T3 Code to verify rules and skills load.")
    if errors:
        print("Antigravity doctor found issues:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Antigravity doctor passed.")
    return 0

def command_opencode_doctor(_: argparse.Namespace) -> int:
    try:
        config = opencode_runtime_config(ROOT)
        status = opencode_sync_status(
            ROOT, config["opencode_agents"], config["skills"], config["global_agents"],
            backup_root=config["opencode_backups"],
        )
        errors = opencode_doctor(
            ROOT, config["opencode_agents"], config["skills"], config["global_agents"],
            backup_root=config["opencode_backups"],
        )
    except (CheckError, OSError) as exc:
        errors = [str(exc)]
        status = None
    if status:
        _print_skill_routing(status)
    if shutil.which("opencode") is None:
        print("Live smoke: pending; the OpenCode CLI is not installed.")
    else:
        print("Live smoke: pending; run a fresh OpenCode session to verify discovery and invocation.")
    if errors:
        print("OpenCode doctor found issues:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("OpenCode structural checks passed: shared skills and managed global instructions agree with the canonical source.")
    return 0


def command_updates(_: argparse.Namespace) -> int:
    failures = False
    for result in sorted(source_updates(ROOT), key=lambda value: (value.repository, value.path, value.ref)):
        print(f"{result.status:<16} {result.repository}@{result.ref}:{result.path} — {result.detail}")
        failures |= result.status == "invalid"
    return 1 if failures else 0


def codex_handoff_warnings(codex_config: Path, handoff_repo: Path) -> list[str]:
    """Check handoff file access separately from Git permissions."""
    try:
        import tomllib

        data = tomllib.loads(codex_config.read_text(encoding="utf-8")) if codex_config.is_file() else {}
    except (OSError, ValueError) as exc:
        return [f"Codex config could not be read: {codex_config} ({exc})"]
    if data.get("sandbox_mode") in (None, "danger-full-access"):
        return []
    no_approval = data.get("approval_policy") == "never"
    if data.get("sandbox_mode") == "read-only":
        if no_approval:
            return [f"Codex is read-only and approvals are disabled. Allow approval to write and commit handoffs in {handoff_repo}."]
        return []
    workspace = data.get("sandbox_workspace_write") or {}
    target = _absolute_path(handoff_repo).resolve(strict=False)
    roots = [_absolute_path(Path(root)).resolve(strict=False) for root in workspace.get("writable_roots", [])]
    warnings = []
    if not any(target.is_relative_to(root) for root in roots):
        warnings.append(f'Codex lacks a writable root for handoffs. Add "{target}" to [sandbox_workspace_write] writable_roots in {codex_config}.')
    if no_approval:
        reason = f"workspace-write protects {target}/.git"
        if not workspace.get("network_access", False):
            reason += " and blocks network access for pull and push"
        warnings.append(f'Codex cannot publish handoffs because {reason}. Set approval_policy to "on-request" to approve Git commands.')
    return warnings


def command_doctor(args: argparse.Namespace) -> int:
    try:
        config = runtime_config(ROOT); errors = doctor(ROOT, config["skills"], config["global_agents"])
    except (CheckError, OSError) as exc:
        errors = [str(exc)]
    raw = read_json(ROOT / "config" / "runtime.json")
    if isinstance(raw.get("handoff_repo"), str) and isinstance(raw.get("codex_config"), str):
        for warning in codex_handoff_warnings(Path(os.path.expanduser(raw["codex_config"])), Path(os.path.expanduser(raw["handoff_repo"]))):
            print(f"Warning: {warning}")
    if args.smoke: print("Smoke routing scenarios require a fresh Codex task; structural discovery is checked here.")
    if errors:
        print("Doctor found issues:")
        for error in errors: print(f"- {error}")
        return 1
    print("Doctor passed: source, runtime, global instructions, and executable tools agree."); return 0


def command_capabilities(args: argparse.Namespace) -> int:
    try:
        import capabilities

        report = capabilities.build_report(
            ROOT,
            warning_threshold_tokens=args.catalog_warning_tokens,
            skill_id=args.skill,
        )
    except (CheckError, OSError) as exc:
        print(f"Capability report failed: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(capabilities.render_report(report))
    return 0


def claude_read_permission_warnings(settings_path: Path, targets: Sequence[Path]) -> list[str]:
    """Warn when Claude settings would prompt before a skill reads its own reference files."""
    return claude_permission_warnings(settings_path, "Read", targets, "skills will prompt before opening their references")


def claude_permission_warnings(settings_path: Path, tool: str, targets: Sequence[Path], consequence: str) -> list[str]:
    """Warn when Claude settings lack a `<tool>(<path>/**)` allow rule covering each target."""
    try:
        settings = read_json(settings_path) if settings_path.is_file() else {}
    except (OSError, ValueError, CheckError):
        return [f"Claude settings could not be read: {settings_path}"]
    permissions = settings.get("permissions") if isinstance(settings, dict) else None
    permissions = permissions if isinstance(permissions, dict) else {}
    if permissions.get("defaultMode") == "bypassPermissions":
        return []
    allowed: list[Path] = []
    for rule in permissions.get("allow") or []:
        if not isinstance(rule, str):
            continue
        if rule == tool:
            return []
        match = re.fullmatch(rf"{tool}\((.+?)(?:/\*\*?)?\)", rule)
        if match:
            allowed.append(_absolute_path(Path(match.group(1)).expanduser()).resolve(strict=False))
    warnings = []
    for target in targets:
        resolved = _absolute_path(target).resolve(strict=False)
        if not any(resolved == base or base in resolved.parents for base in allowed):
            rule_path = str(target).replace(str(Path.home()), "~", 1)
            warnings.append(f"Claude settings do not allow {tool} on {target}; {consequence}. Add `{tool}({rule_path}/**)` to permissions.allow in {settings_path}.")
    return warnings


def command_claude_doctor(_: argparse.Namespace) -> int:
    try:
        config = claude_runtime_config(ROOT)
        errors = claude_doctor(
            ROOT, config["claude_skills"], config["claude_runtime"],
            config["claude_rules"], config["global_agents"], config["skills"],
            backup_root=config["claude_backups"], global_link=config.get("claude_global"),
        )
        status = claude_sync_status(
            ROOT, config["claude_skills"], config["claude_runtime"],
            config["claude_rules"], config["global_agents"], config["skills"],
            backup_root=config["claude_backups"],
        )
        if "claude_settings" in config:
            errors = sorted(set(errors) | set(claude_plugin_settings_errors(config["claude_settings"])))
    except (CheckError, OSError) as exc:
        errors = [str(exc)]
        status = None
    if status and status.unsupported:
        print(f"Routing limitation: Claude does not natively enforce supporting-only invocation for {len(status.unsupported)} skill(s); the elias-mods plugin guard is warn-only unless skill_guard_refuse is on.")
    if "config" in locals() and "claude_settings" in config:
        for warning in claude_read_permission_warnings(config["claude_settings"], [config["claude_skills"], config["claude_runtime"]]):
            print(f"Warning: {warning}")
        if "handoff_repo" in config:
            handoffs = config["handoff_repo"] / "handoffs"
            for tool in ("Read", "Edit"):
                targets = [handoffs]
                if tool == "Read" and "legacy_handoffs" in config:
                    targets.append(config["legacy_handoffs"])
                for warning in claude_permission_warnings(config["claude_settings"], tool, targets, "handoff or pickup may prompt or fail"):
                    print(f"Warning: {warning}")
    if errors:
        print("Claude doctor found issues:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Claude doctor passed: the ekit plugin is enabled, and the routing rules and managed links agree with the canonical source.")
    return 0


def _t3_settings_module() -> Any:
    # Run as a script, this module is __main__; register it as `skills` so
    # t3_settings shares its CheckError instead of importing a second copy.
    sys.modules.setdefault("skills", sys.modules[__name__])
    import t3_settings
    return t3_settings


def command_t3_sync(args: argparse.Namespace) -> int:
    t3_settings = _t3_settings_module()
    try:
        paths = t3_settings.runtime_paths(ROOT)
        if args.settings_target:
            paths.settings = Path(args.settings_target).expanduser()
        result = t3_settings.plan(ROOT, paths)
        print(f"T3 Code settings: {paths.settings} ({'change' if result.changes else 'unchanged'})")
        for heading, values in (("managed change", result.changes), ("skipped", result.skipped)):
            print(f"{heading}: {len(values)}")
            for value in values:
                print(f"  {value}")
        if result.changes:
            print(f"Rollback: apply saves the current file under {paths.backups}/<timestamp>/settings.json")
        if not args.apply:
            return 0
        backup = t3_settings.apply(ROOT, paths)
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if backup is None:
        print("Already current; no files changed.")
    else:
        print(f"Applied. Rollback snapshot: {backup}")
    return 0


def command_t3_doctor(_: argparse.Namespace) -> int:
    t3_settings = _t3_settings_module()
    try:
        errors, warnings = t3_settings.doctor(ROOT, t3_settings.runtime_paths(ROOT))
    except (CheckError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"warning: {warning}")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print("T3 doctor failed: run `python3 scripts/skills.py t3-sync` to review the managed changes.", file=sys.stderr)
        return 1
    print("T3 doctor passed: managed T3 Code settings match the canonical source.")
    return 0


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    commands = result.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check"); check.add_argument("--list", action="store_true"); check.set_defaults(func=command_check)
    catalog_command = commands.add_parser("catalog", help="preview or write the generated Skill catalogue and README workflow table")
    catalog_command.add_argument("--apply", action="store_true", help="write generated changes to the repository")
    catalog_command.set_defaults(func=command_catalog)
    sync = commands.add_parser("sync"); sync.add_argument("--apply", action="store_true"); sync.add_argument("--adopt-unmanaged", action="store_true", help="back up and replace an existing unmarked runtime during the one-time cutover"); sync.add_argument("--target"); sync.add_argument("--global-target"); sync.add_argument("--backup-root"); sync.set_defaults(func=command_sync)
    claude_plugin = commands.add_parser("claude-plugin", help="preview or write the ekit plugin's skills, the Claude copy of every active skill")
    claude_plugin.add_argument("--apply", action="store_true", help="write generated changes to the repository")
    claude_plugin.set_defaults(func=command_claude_plugin)
    claude_sync = commands.add_parser("claude-sync", help="preview or apply the Claude Code routing rules and instruction link; skills come from the ekit plugin")
    claude_sync.add_argument("--apply", action="store_true")
    claude_sync.add_argument("--skills-target")
    claude_sync.add_argument("--runtime-target")
    claude_sync.add_argument("--rules-target")
    claude_sync.add_argument("--global-target")
    claude_sync.add_argument("--codex-skills-target")
    claude_sync.add_argument("--backup-root")
    claude_sync.set_defaults(func=command_claude_sync)
    opencode_sync = commands.add_parser("opencode-sync", help="preview or apply OpenCode's shared skill and instruction setup")
    opencode_sync.add_argument("--apply", action="store_true")
    opencode_sync.add_argument("--agents-target")
    opencode_sync.add_argument("--skills-target")
    opencode_sync.add_argument("--global-target")
    opencode_sync.add_argument("--backup-root")
    opencode_sync.set_defaults(func=command_opencode_sync)
    updates = commands.add_parser("updates"); updates.set_defaults(func=command_updates)
    doctor_command = commands.add_parser("doctor"); doctor_command.add_argument("--smoke", action="store_true"); doctor_command.set_defaults(func=command_doctor)
    capability_command = commands.add_parser("capabilities", help="report agent routing, tool, orchestration, and skill-catalog status")
    capability_command.add_argument("--skill", help="show tool-dependency impact for one active skill")
    capability_command.add_argument("--catalog-warning-tokens", type=int, help="set a local catalog warning threshold (not a published product limit)")
    capability_command.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    capability_command.set_defaults(func=command_capabilities)
    claude_doctor_command = commands.add_parser("claude-doctor", help="check the installed Claude Code projection")
    claude_doctor_command.set_defaults(func=command_claude_doctor)
    opencode_doctor_command = commands.add_parser("opencode-doctor", help="check OpenCode's shared skills and global instructions")
    opencode_doctor_command.set_defaults(func=command_opencode_doctor)
    t3_sync = commands.add_parser("t3-sync", help="preview or apply EKit-managed T3 Code settings")
    t3_sync.add_argument("--apply", action="store_true")
    t3_sync.add_argument("--settings-target")
    t3_sync.set_defaults(func=command_t3_sync)
    t3_doctor_command = commands.add_parser("t3-doctor", help="check EKit-managed T3 Code settings and leftover worktrees")
    t3_doctor_command.set_defaults(func=command_t3_doctor)
    antigravity_sync = commands.add_parser("antigravity-sync", help="preview or apply Antigravity's shared skill and instruction setup")
    antigravity_sync.add_argument("--apply", action="store_true")
    antigravity_sync.add_argument("--rollback", help="restore previous Antigravity rule files and skills link from a backup snapshot directory")
    antigravity_sync.add_argument("--config-dir")
    antigravity_sync.add_argument("--profiles-root")
    antigravity_sync.add_argument("--skills-target")
    antigravity_sync.add_argument("--global-target")
    antigravity_sync.add_argument("--backup-root")
    antigravity_sync.set_defaults(func=command_antigravity_sync)
    antigravity_doctor_command = commands.add_parser("antigravity-doctor", help="check Antigravity's shared skills and global rules")
    antigravity_doctor_command.set_defaults(func=command_antigravity_doctor)
    return result


if __name__ == "__main__":
    arguments = parser().parse_args()
    raise SystemExit(arguments.func(arguments))
