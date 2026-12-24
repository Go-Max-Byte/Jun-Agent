"""Check one handoff file. Usage: python scripts/check_handoff.py handoffs/T-001-backend.md
Exit 0 = PASS (next agent may start), 1 = FAIL (send back), 2 = well formed but not ready."""
import re
import sys
from pathlib import Path

from common import AGENTS, ID, files_in, outputs, read_fields

REQUIRED = ("task_id", "from", "to", "status", "output", "evidence", "done_check", "open_questions")
STATUSES = ("ready", "blocked", "needs_decision")
EMPTY = {"", "none", "n/a", "na", "-", "tbd", "todo"}


def check(path):
    path = Path(path)
    if not path.is_file():
        return 1, [f"handoff file not found: {path.name}"]
    f, bad = read_fields(path), []
    for key in REQUIRED:
        if not f.get(key):
            bad.append(f"missing or empty field: {key}")
    if bad:
        return 1, bad
    name = re.fullmatch(rf"({ID})-({'|'.join(AGENTS)})\.md", path.name)
    if not name:
        bad.append("file name must be <task-id>-<agent>.md")
    elif (f["task_id"], f["from"]) != name.groups():
        bad.append("task_id/from do not match the file name")
    if f["status"] not in STATUSES:
        bad.append(f"status must be one of {', '.join(STATUSES)}; got '{f['status']}'")
    if f["evidence"].lower() in EMPTY:
        bad.append("evidence is empty: list sources or test output")
    if not re.match(r"(pass|fail)\b", f["done_check"]):
        bad.append("done_check must start with pass or fail")
    if f["status"] == "ready":
        outs = outputs(f["output"])
        if not outs or any(o is None or not any(x.stat().st_size for x in files_in(o)) for o in outs):
            bad.append(f"output file missing or empty: {f['output']}")
        if f["done_check"].startswith("fail"):
            bad.append(f"done_check failed: {f['done_check']}")
    if bad:
        return 1, bad
    if f["status"] != "ready":
        return 2, [f"status is {f['status']}: {f['open_questions']}"]
    return 0, []


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    code, notes = check(sys.argv[1])
    print({0: "PASS", 1: "FAIL", 2: "NOT READY"}[code])
    for note in notes:
        print(" -", note)
    sys.exit(code)
