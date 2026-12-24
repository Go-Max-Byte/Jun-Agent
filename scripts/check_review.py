"""Add up a review against evals/rubric.yaml. Usage: python scripts/check_review.py reviews/T-002.md
The script does the arithmetic and the pass/fail decision, not the model."""
import re
import sys
from pathlib import Path

from common import ROOT, files_in, load_config, outputs, read_fields


def reviewed_outputs(task_id):
    """Paths a task handed over, read from its handoff."""
    out = []
    for h in (ROOT / "handoffs").glob(f"{task_id}-*.md"):
        if not h.stem.endswith("-reviewer"):
            out += [o for o in outputs(read_fields(h).get("output", "")) if o]
    return out


def check(path):
    """Return (passed, total, problems)."""
    path = Path(path)
    if not path.is_file():
        return False, 0, [f"no review file: {path.name}"]
    rubric = load_config(ROOT / "evals/rubric.yaml")
    f, total, bad = read_fields(path), 0, []
    if f.get("task") != path.stem:
        bad.append(f"task must be {path.stem}")
    for name, most in rubric["points"].items():
        m = re.fullmatch(r"(pass|fail)\s+(\d+)", f.get(name, ""))
        if not m:
            bad.append(f"{name}: expected 'pass <points>' or 'fail <points>'")
            continue
        got = int(m.group(2))
        if got > int(most):
            bad.append(f"{name}: {got} is more than the maximum {most}")
            continue
        total += got
        if m.group(1) == "fail" and name in rubric["must_pass"]:
            bad.append(f"{name}: must-pass check failed")
    if total < int(rubric["pass_score"]):
        bad.append(f"total {total} is below {rubric['pass_score']}")
    work = [x for o in reviewed_outputs(path.stem) for x in files_in(o)]
    if not work:
        bad.append("the reviewed work was not found")
    elif max(x.stat().st_mtime for x in work) > path.stat().st_mtime:
        bad.append("work changed after this review: review it again")
    return not bad, total, bad


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ok, score, notes = check(sys.argv[1])
    print(f"{'PASS' if ok else 'FAIL'} {score}/100")
    for note in notes:
        print(" -", note)
    sys.exit(not ok)
