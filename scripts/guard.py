"""PreToolUse hook: runs before every tool call and enforces config/permissions.yaml.
Anything not on a list there is blocked until you type APPROVE <id>."""
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from check_handoff import check as check_handoff
from common import (AGENTS, ID, ROOT, describe, inside, load_config, load_queue, matches, now,
                    record)

FILE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
SHELLS = {"Bash", "PowerShell"}
HOW = ("Write the request to approvals/pending.md, show it to the user, and end your turn. "
       "Only the user typing APPROVE <id> unlocks it.")


CALL = {}


def reply(decision, reason):
    record("blocked" if decision == "deny" else "waiting", CALL,
           f"{describe(CALL.get('tool_name', ''), CALL.get('tool_input') or {})}. {reason}")
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": reason}}))
    sys.exit(0)


def deny(reason):
    reply("deny", reason)


def use_grant(tool, tool_input, rel=None):
    """Use up a matching approval, or deny."""
    for path in sorted((ROOT / "approvals/granted").glob("*.json")):
        g = json.loads(path.read_text(encoding="utf-8"))
        if g["tool"] != tool or datetime.fromisoformat(g["expires"]) < datetime.now().astimezone():
            continue
        if rel is not None:
            match = g["target"].replace("\\", "/").lower() == rel
        elif tool in SHELLS:
            match = tool_input.get("command", "").strip() == g["target"]
        else:
            match = g["target"] in json.dumps(tool_input, ensure_ascii=False)
        if not match:
            continue
        if g["file"] != "none":
            f = inside(g["file"])
            if not f or not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != g["sha256"]:
                deny(f"{g['file']} changed after approval {g['task_id']}. Ask again.")
        path.unlink()
        with open(ROOT / "approvals/log.md", "a", encoding="utf-8") as log:
            log.write(f"| {now()} | {g['task_id']} | USED | {tool} | {g['target']} | |\n")
        reply("ask", f"Approval {g['task_id']} used. Check this exact call before it runs.")
    deny(f"{tool} needs approval. {HOW}")


def check_write(agent, tool, tool_input, cfg):
    raw = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    path = inside(raw) if raw else None
    if path is None:
        deny("Writing outside the project folder is not allowed.")
    rel = path.relative_to(ROOT).as_posix().lower()
    if rel == "approvals/log.md" or rel.startswith("approvals/granted"):
        deny("Approval records are written only by the approval script.")
    if any(matches(rel, p) for p in cfg.get(f"{agent}_writes") or []):
        return
    if agent != "lead":
        deny(f"The {agent} may only write to: {', '.join(cfg.get(f'{agent}_writes') or ['nothing'])}")
    use_grant(tool, tool_input, rel)


def check_dispatch(agent, tool_input):
    if agent != "lead":
        deny("Only the lead hands out tasks.")
    to = tool_input.get("subagent_type", "")
    if to not in AGENTS:
        deny(f"Use one of the team's specialists: {', '.join(AGENTS)}")
    m = re.search(rf"\b{ID}\b", tool_input.get("prompt", ""))
    if not m:
        deny("Start the prompt with the id of the task being handed out.")
    queue = {t["id"]: t for t in load_queue()}
    task = queue.get(m.group())
    if not task or task["owner"] != to:
        deny(f"{m.group()} is not in tasks/queue.json with owner {to}.")
    if task["status"] == "blocked":
        deny(f"{task['id']} is blocked. Put it in the brief for the user.")
    for dep in task["depends_on"]:
        owner = queue[dep]["owner"]
        code, notes = check_handoff(ROOT / f"handoffs/{dep}-{owner}.md")
        if code:
            deny(f"Handoff from {dep} has not passed: {'; '.join(notes)}")


def command_on(patterns, cmd):
    """Does the command match a listed shape? {path} is inside projects/, {pkg} is a package name."""
    cmd = re.sub(r"^(python3|py)(?= )", "python", cmd)
    if ".." in cmd:
        return False
    for p in patterns or []:
        rx = re.escape(p).replace(r"\{path\}", r"projects/[\w./-]+").replace(r"\{pkg\}", r"[@\w][@\w./-]*")
        if re.fullmatch(rx, cmd):
            return True
    return False


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    CALL.update(data)
    tool, tool_input = data["tool_name"], data.get("tool_input") or {}
    agent = data.get("agent_type") or "lead"
    if (ROOT / "STOP.flag").exists():
        deny("STOP.flag is present. Stop now. Only the user removes it.")
    cfg = load_config(ROOT / "config/permissions.yaml")
    if agent != "lead" and agent not in AGENTS:
        deny(f"'{agent}' is not part of this team.")
    if tool in FILE_TOOLS:
        check_write(agent, tool, tool_input, cfg)
    elif tool in ("Agent", "Task"):
        check_dispatch(agent, tool_input)
    elif tool in cfg["web_tools"]:
        if agent not in cfg["agents_with_web"]:
            deny(f"The {agent} does not use the web. Give the question to the researcher.")
    elif tool in SHELLS:
        cmd = tool_input.get("command", "").strip()
        m = re.fullmatch(r"(?:python3?|py) scripts/(\w+\.py)((?: [\w./-]+)*)", cmd)
        at_root = Path(data.get("cwd") or ROOT).resolve() == ROOT
        if m and m.group(1) in cfg["safe_scripts"] and at_root:
            pass
        elif at_root and agent in cfg["agents_with_commands"] and command_on(cfg["test_commands"], cmd):
            pass  # Claude Code's own permission prompt still applies
        elif at_root and agent in cfg["agents_with_commands"] and command_on(cfg["ask_commands"], cmd):
            reply("ask", "This command runs or installs code. Check it before you allow it.")
        elif agent != "lead":
            deny("Not on the command lists in config/permissions.yaml. Do not work around this: "
                 "hand off with status needs_decision and give the exact command.")
        else:
            use_grant(tool, tool_input)
    elif tool not in cfg["safe_tools"]:
        if agent != "lead":
            deny(f"The {agent} may not use {tool}.")
        use_grant(tool, tool_input)
    more = {}
    if tool in ("Agent", "Task"):
        more = {"to": tool_input["subagent_type"],
                "task": re.search(rf"\b{ID}\b", tool_input["prompt"]).group()}
    record("tool", data, describe(tool, tool_input), **more)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # any fault blocks the call instead of letting it through
        print(f"guard.py error, call blocked: {e!r}", file=sys.stderr)
        sys.exit(2)
