"""Shared helpers. Python standard library only."""
import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ("frontend", "backend", "database", "robotics", "electrical", "mechanical",
          "instructions", "researcher", "reviewer")
SKIP_DIRS = {"bin", "obj", "node_modules", "__pycache__", ".pytest_cache", "dist", ".vs"}
ID = r"[A-Z]-\d{3,}"


def load_config(path):
    """Parse the small YAML subset used in config/ and evals/:
    `key: value`, or `key:` followed by indented `- item` or `name: value` lines."""
    data, section = {}, None
    for n, raw in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(), 1):
        line = re.sub(r"(^|\s)#.*$", "", raw).rstrip()
        if not line.strip():
            continue
        body = line.strip()
        if line[0] in " \t":
            if section is None:
                raise ValueError(f"{path}:{n}: indented line outside a section")
            if body.startswith("- "):
                if data[section] is None:
                    data[section] = []
                data[section].append(body[2:].strip().strip("\"'"))
            else:
                key, sep, val = body.partition(":")
                if not sep:
                    raise ValueError(f"{path}:{n}: expected 'name: value'")
                if data[section] is None:
                    data[section] = {}
                data[section][key.strip()] = val.strip().strip("\"'")
        else:
            key, sep, val = body.partition(":")
            if not sep:
                raise ValueError(f"{path}:{n}: expected 'key:'")
            val = val.strip().strip("\"'")
            data[key.strip()] = val or None
            section = None if val else key.strip()
    return data


def read_fields(path):
    """Read `key: value` lines (first occurrence wins)."""
    out = {}
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"^\s*(?:[-*]\s+)?([a-z_]+):\s*(.*?)\s*$", line)
        if m and m.group(1) not in out:
            out[m.group(1)] = m.group(2)
    return out


def inside(path):
    """Resolve a project path; return None if it leaves the folder."""
    p = Path(path)
    p = (p if p.is_absolute() else ROOT / p).resolve()
    try:
        p.relative_to(ROOT)
        return p
    except ValueError:
        return None


def files_in(path):
    """A file itself, or every file in a folder except build output."""
    if path.is_file():
        return [path]
    return [f for f in path.rglob("*")
            if f.is_file() and not SKIP_DIRS & set(f.relative_to(path).parts[:-1])]


def outputs(field):
    """Split a handoff's output field into paths. None marks a bad path."""
    return [inside(p.strip()) for p in field.split(",") if p.strip()]


def matches(rel, pattern):
    """Path match where * stays inside one folder and ** crosses folders."""
    rx = "".join({"**": ".*", "*": "[^/]*"}.get(p, re.escape(p))
                 for p in re.split(r"(\*\*|\*)", pattern.lower()))
    return re.fullmatch(rx, rel.lower()) is not None


def describe(tool, tool_input):
    """One short line for the monitor."""
    path = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("notebook_path")
    if path:
        p = inside(path)
        path = p.relative_to(ROOT).as_posix() if p else str(path)
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        return f"Editing {path}"
    if tool == "Read":
        return f"Reading {path}"
    if tool in ("Glob", "Grep"):
        return f"Searching for {tool_input.get('pattern', '')}"
    if tool in ("Bash", "PowerShell"):
        return f"Running {tool_input.get('command', '')}"
    if tool == "WebSearch":
        return f"Searching the web for {tool_input.get('query', '')}"
    if tool == "WebFetch":
        return f"Opening {tool_input.get('url', '')}"
    if tool in ("Agent", "Task"):
        return f"Handing work to {tool_input.get('subagent_type', '')}"
    return f"Using {tool}"


def record(event, data, text="", **more):
    """Add one line for the monitor. Never raises: the monitor must not break the team."""
    try:
        row = {"t": now(), "ev": event, "agent": data.get("agent_type") or "lead",
               "run": data.get("agent_id") or "main", "session": data.get("session_id", ""),
               "text": re.sub(r"\s+", " ", str(text)).strip()[:240], **more}
        log = ROOT / "logs/events.jsonl"
        if event == "session_start" and log.exists() and log.stat().st_size > 5_000_000:
            log.replace(ROOT / "logs/events.old.jsonl")
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def load_queue():
    return json.loads((ROOT / "tasks/queue.json").read_text(encoding="utf-8-sig"))


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")
