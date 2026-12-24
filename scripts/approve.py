"""UserPromptSubmit hook: records APPROVE / REJECT that you type yourself.
The agents cannot write these records, so they cannot approve their own requests."""
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta

from check_review import check as check_review, reviewed_outputs
from common import ID, ROOT, inside, now, read_fields

NEEDED = ("task_id", "action", "tool", "target", "file", "review_score", "reversible")


def say(text):
    print(json.dumps({"systemMessage": text, "hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit", "additionalContext": text}}))
    sys.exit(0)


def log(tid, verdict, req, note=""):
    cells = [now(), tid, verdict, req.get("tool", ""), req.get("target", ""), note]
    with open(ROOT / "approvals/log.md", "a", encoding="utf-8") as f:
        f.write("| " + " | ".join(re.sub(r"[\r\n|]+", " ", c) for c in cells) + " |\n")


def main():
    prompt = json.loads(sys.stdin.buffer.read().decode("utf-8")).get("prompt", "").strip()
    m = re.match(rf"(APPROVE|REJECT)\s+({ID})\b\s*(.*)", prompt, re.S)
    if not m:
        return
    verdict, tid, rest = m.groups()
    pending = ROOT / "approvals/pending.md"
    req = read_fields(pending) if pending.is_file() else {}
    if req.get("task_id") != tid:
        say(f"Not recorded: approvals/pending.md has no request for {tid}.")
    grant = ROOT / f"approvals/granted/{tid}.json"
    if verdict == "REJECT":
        grant.unlink(missing_ok=True)
        log(tid, "REJECTED", req, rest)
        pending.write_text("No pending request.\n", encoding="utf-8")
        say(f"{tid} rejected and logged. Do not run it.")
    if rest:
        say(f"Not approved: send exactly 'APPROVE {tid}' with nothing after it.")
    missing = [k for k in NEEDED if not req.get(k)]
    if missing:
        say(f"Not approved: the request is missing {', '.join(missing)}.")
    digest = ""
    if req["file"] != "none":
        f = inside(req["file"])
        if not f or not f.is_file():
            say(f"Not approved: {req['file']} was not found in the project.")
        digest = hashlib.sha256(f.read_bytes()).hexdigest()
        if (ROOT / "projects") in f.parents:
            if not any(o == f or o in f.parents for o in reviewed_outputs(tid)):
                say(f"Not approved: {req['file']} is not part of the work handed over in {tid}.")
            ok, score, notes = check_review(ROOT / f"reviews/{tid}.md")
            if not ok:
                say(f"Not approved: {req['file']} has no passing review ({score}/100). {'; '.join(notes)}")
    expires = (datetime.now().astimezone() + timedelta(hours=1)).isoformat(timespec="seconds")
    grant.parent.mkdir(parents=True, exist_ok=True)
    grant.write_text(json.dumps({"task_id": tid, "tool": req["tool"], "target": req["target"],
                                 "file": req["file"], "sha256": digest, "expires": expires}, indent=2),
                     encoding="utf-8")
    log(tid, "APPROVED", req)
    pending.write_text("No pending request.\n", encoding="utf-8")
    say(f"{tid} approved for one use within 1 hour: {req['action']} | {req['tool']} | {req['target']} | {req['file']}")


if __name__ == "__main__":
    main()
