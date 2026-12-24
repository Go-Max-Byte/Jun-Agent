"""Check tasks/queue.json. Usage: python scripts/check_queue.py"""
import re
import sys

from common import AGENTS, ID, ROOT, load_config, load_queue

FIELDS = ("id", "owner", "input", "done_when", "depends_on", "status", "retries")
STATUSES = ("queued", "in_progress", "done", "retry", "blocked")


def check(queue):
    if not isinstance(queue, list):
        return ["queue must be a JSON list"]
    limit = int(load_config(ROOT / "evals/rubric.yaml")["max_retries"])
    bad, deps = [], {}
    for i, t in enumerate(queue):
        if not isinstance(t, dict):
            bad.append(f"item {i}: not an object")
            continue
        tid = str(t.get("id", f"item {i}"))
        missing = [k for k in FIELDS if k not in t]
        if missing:
            bad.append(f"{tid}: missing {', '.join(missing)}")
            continue
        if not re.fullmatch(ID, tid):
            bad.append(f"{tid}: id must look like T-001")
        if tid in deps:
            bad.append(f"{tid}: duplicate id")
        if t["owner"] not in AGENTS:
            bad.append(f"{tid}: owner must be exactly one of {', '.join(AGENTS)}")
        if t["status"] not in STATUSES:
            bad.append(f"{tid}: unknown status {t['status']}")
        if not t["input"] or not str(t["done_when"]).strip():
            bad.append(f"{tid}: input and done_when cannot be empty")
        if not isinstance(t["retries"], int) or t["retries"] < 0:
            bad.append(f"{tid}: retries must be a whole number")
        elif t["retries"] > limit:
            bad.append(f"{tid}: over {limit} retries, must be blocked")
        if not isinstance(t["depends_on"], list):
            bad.append(f"{tid}: depends_on must be a list")
            deps[tid] = []
        else:
            deps[tid] = t["depends_on"]
    for tid, ds in deps.items():
        bad += [f"{tid}: depends on unknown task {d}" for d in ds if d not in deps]
    left = {k: {d for d in v if d in deps} for k, v in deps.items()}
    while left:
        free = [k for k, v in left.items() if not v]
        if not free:
            bad.append("circular dependency: " + ", ".join(left))
            break
        for k in free:
            del left[k]
        for v in left.values():
            v.difference_update(free)
    return bad


if __name__ == "__main__":
    try:
        problems = check(load_queue())
    except (OSError, ValueError) as e:
        problems = [f"cannot read queue: {e}"]
    print("FAIL" if problems else "PASS")
    for p in problems:
        print(" -", p)
    sys.exit(bool(problems))
