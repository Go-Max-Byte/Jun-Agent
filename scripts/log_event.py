"""Hook for the other events: writes one line to logs/events.jsonl for the monitor.
Usage: log_event.py <event name>. It never blocks the team."""
import json
import sys

from common import describe, record

if __name__ == "__main__":
    try:
        d = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        ev = sys.argv[1]
        text = {
            "prompt": d.get("prompt"),
            "agent_done": d.get("last_assistant_message"),
            "turn_done": d.get("last_assistant_message"),
            "error": f"{d.get('error', '')} {d.get('error_details', '')}",
        }.get(ev)
        if ev in ("waiting", "tool_done", "tool_failed"):
            text = describe(d.get("tool_name", ""), d.get("tool_input") or {})
        if ev == "tool_failed":
            text += f" failed: {d.get('error', '')}"
        record(ev, d, text or "")
    except Exception:
        pass
