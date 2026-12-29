#!/usr/bin/env python3
"""Check that a pull request body has one final `Routing:` line in the agreed format."""
import re
import sys

FORMAT = (
    "Routing: implemented=<role>/<model>@<effort> reviewed=<none (small: <reason>)|<role>/<model>@<effort>>"
    "[ (fallback: <reason>)][ (same-model: <reason>)][ (unknown effort: <reason>)]"
    " rounds=<n> findings=<raised>/<accepted> switches=<none|summary>"
    " principal=<none|<model>@<effort>×<uses>> rework=<none|summary>"
)
ROLES = {
    "implemented": ("Lead", "Engineer", "Helper"),
    "reviewed": ("Lead", "Engineer", "Reviewer", "Principal"),
}
EFFORTS = ("low", "medium", "high", "xhigh", "max")

# A reason holds some text, and may hold one level of brackets, such as "gone (expired)".
REASON = r"(?=\(?[^\s()])(?:[^()]|\([^()]*\))+"
LINE = re.compile(
    r"Routing: implemented=(?P<implemented>\S+) reviewed=(?P<reviewed>\S+)"
    rf"(?P<notes>(?: \((?:small|fallback|same-model|unknown effort): {REASON}\))*)"
    r" rounds=(?P<rounds>\S+) findings=(?P<findings>\S+)"
    r" switches=(?P<switches>\S.*?) principal=(?P<principal>\S+) rework=(?P<rework>\S.*)"
)
MODEL = r"[a-z0-9][a-z0-9._/-]*"


def check_entries(field, value):
    """Return problems with a comma-separated list of role/model@effort entries."""
    problems = []
    for entry in value.split(","):
        match = re.fullmatch(rf"([^/@]+)/({MODEL})(?:@(.+))?", entry)
        if not match:
            problems.append(f"{field}: '{entry}' isn't <role>/<model>@<effort>")
            continue
        role, _, effort = match.groups()
        if role not in ROLES[field]:
            problems.append(f"{field}: role '{role}' isn't one of {', '.join(ROLES[field])}")
        if effort is None:
            problems.append(f"{field}: '{entry}' has no effort level")
        elif effort not in (*EFFORTS, "unknown"):
            problems.append(f"{field}: effort '{effort}' isn't one of {', '.join(EFFORTS)}")
    return problems


def check(body):
    """Return the problems found in a pull request body, or an empty list."""
    lines = [line.strip() for line in body.splitlines()]
    lines = [line for line in lines if line.startswith("Routing:")]
    if len(lines) != 1:
        return [f"expected one line starting 'Routing:', found {len(lines)}"]

    match = LINE.fullmatch(lines[0])
    if not match:
        return ["the line doesn't follow the format"]

    problems = check_entries("implemented", match["implemented"])
    unreviewed = match["reviewed"] == "none"
    kinds = re.findall(rf" \((small|fallback|same-model|unknown effort): {REASON}\)", match["notes"])
    if kinds.count("small") != unreviewed or (unreviewed and kinds[0] != "small"):
        problems.append("reviewed: 'none' needs one ' (small: <reason>)' right after it, and only 'none' may have it")
    if unreviewed:
        if [kind for kind in kinds if kind != "small"] not in ([], ["unknown effort"]):
            problems.append("an unreviewed change takes only a small note and one unknown effort note")
        if match["rounds"] != "0" or match["findings"] != "0/0":
            problems.append("an unreviewed change has rounds=0 and findings=0/0")
    else:
        problems += check_entries("reviewed", match["reviewed"])
    if not unreviewed and not re.fullmatch(r"[1-9]\d*", match["rounds"]):
        problems.append(f"rounds: '{match['rounds']}' isn't a whole number above 0")

    findings = re.fullmatch(r"(\d+)/(\d+)", match["findings"])
    if not findings:
        problems.append(f"findings: '{match['findings']}' isn't <raised>/<accepted>")
    elif int(findings[2]) > int(findings[1]):
        problems.append("findings: more accepted than raised")

    efforts = "|".join((*EFFORTS, "unknown"))
    if not re.fullmatch(rf"none|{MODEL}@(?:{efforts})×[1-9]\d*", match["principal"]):
        problems.append(f"principal: '{match['principal']}' isn't none or <model>@<effort>×<uses>")

    people = ",".join((match["implemented"], match["reviewed"], match["principal"]))
    if "@unknown" in people and "unknown effort" not in kinds:
        problems.append(
            "an effort is unknown with no reason: read $CLAUDE_EFFORT, "
            "or add ' (unknown effort: <reason>)' after the reviewers"
        )
    return problems


def main(arguments):
    if len(arguments) != 1:
        print("usage: check_routing.py <PR body file, or - for standard input>", file=sys.stderr)
        return 2
    if arguments[0] == "-":
        body = sys.stdin.read()
    else:
        try:
            with open(arguments[0], encoding="utf-8") as file:
                body = file.read()
        except OSError as error:
            print(f"can't read {arguments[0]}: {error.strerror}", file=sys.stderr)
            return 2

    problems = check(body)
    if not problems:
        print("Routing line OK")
        return 0
    for problem in problems:
        print(f"- {problem}", file=sys.stderr)
    print(f"Expected: {FORMAT}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
