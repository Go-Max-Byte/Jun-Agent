"""Live monitor for the agent team. Run: python dashboard/server.py
Python standard library only. Serves this computer only (127.0.0.1)."""
import json
import re
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Timer
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from common import AGENTS, ROOT, SKIP_DIRS, files_in, load_queue, now, outputs, read_fields  # noqa: E402

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
EVENTS = ROOT / "logs/events.jsonl"
VIEWABLE = ("projects", "research", "handoffs", "reviews", "tasks", "workspace", "approvals", "audits", "evals")


class Board:
    """Turns the event log into the current state of every agent."""

    def __init__(self):
        self.lock = Lock()
        self.reset()

    def reset(self):
        self.pos = 0
        self.runs = {}        # (session, agent, run) -> state of one running agent
        self.last = {}        # agent -> how its latest run ended
        self.handed = {}      # agent -> task ids handed out but not started yet
        self.feed = []

    def read(self):
        size = EVENTS.stat().st_size if EVENTS.exists() else 0
        if size < self.pos:
            self.reset()
        if size == self.pos:
            return
        with open(EVENTS, "rb") as f:
            f.seek(self.pos)
            chunk = f.read()
        end = chunk.rfind(b"\n") + 1   # leave a half-written line for next time
        self.pos += end
        for line in chunk[:end].splitlines():
            try:
                self.apply(json.loads(line))
            except (ValueError, KeyError):
                continue
        self.feed = self.feed[-400:]

    def apply(self, e):
        ev, agent, key = e["ev"], e["agent"], (e["session"], e["agent"], e["run"])
        if ev in ("session_start", "session_end"):
            for k in [k for k in self.runs if k[0] == e["session"]]:
                del self.runs[k]
            self.handed = {}
            return
        if ev in ("agent_done", "turn_done", "error"):
            run = self.runs.pop(key, {})
            if ev == "error":     # the whole turn failed, so its specialists stopped too
                for k in [k for k in self.runs if k[0] == e["session"]]:
                    del self.runs[k]
            self.last[agent] = {"at": e["t"], "text": e["text"], "task": run.get("task"), "failed": ev == "error"}
        else:
            run = self.runs.setdefault(key, {"since": e["t"], "task": None})
            if ev == "agent_start" and self.handed.get(agent):
                run["task"] = self.handed[agent].pop(0)
            run.update(at=e["t"], waiting=ev == "waiting")
            if ev in ("tool", "waiting"):
                run["action"] = e["text"]
            elif ev in ("prompt", "agent_start"):
                run["action"] = "Reading the request"
            if e.get("to"):
                self.handed.setdefault(e["to"], []).append(e["task"])
        if ev != "tool_done":
            self.feed.append({k: e.get(k) for k in ("t", "ev", "agent", "text")})

    def state(self):
        with self.lock:
            self.read()
            agents = {}
            for name in ("lead", *AGENTS):
                runs = [r for k, r in self.runs.items() if k[1] == name]
                pick = next((r for r in runs if r.get("waiting")), max(runs, key=lambda r: r["at"]) if runs else None)
                last = self.last.get(name)
                agents[name] = {
                    "state": "waiting" if pick and pick.get("waiting") else "working" if pick
                             else "failed" if last and last["failed"] else "idle",
                    "runs": len(runs), "task": pick["task"] if pick else None,
                    "action": pick.get("action") if pick else None,
                    "since": pick["since"] if pick else None, "at": pick["at"] if pick else None, "last": last}
            feed = self.feed[::-1]
        queue, problem = [], None
        try:
            queue = [t for t in load_queue() if isinstance(t, dict)]
        except (OSError, ValueError):
            problem = "tasks/queue.json cannot be read"
        for t in queue:
            t["files"] = task_files(str(t.get("id", "")))
        needs = [{"kind": "permission", "agent": n, "text": a["action"]} for n, a in agents.items() if a["state"] == "waiting"]
        req = fields("approvals/pending.md")
        if req.get("task_id"):
            needs.append({"kind": "approval", "id": req["task_id"], "text": f"{req.get('action', '')}: {req.get('target', '')}"})
        for t in queue:
            if t.get("status") == "done":
                continue
            h = fields(f"handoffs/{t.get('id')}-{t.get('owner')}.md")
            if t.get("status") == "blocked" or h.get("status") == "needs_decision":
                needs.append({"kind": "blocked", "id": t.get("id"), "agent": t.get("owner"),
                              "text": h.get("open_questions") or "No reason recorded"})
        return {"now": now(), "stopped": (ROOT / "STOP.flag").exists(), "started": EVENTS.exists(),
                "agents": agents, "tasks": queue, "problem": problem, "needs": needs, "feed": feed}


def fields(rel):
    try:
        return read_fields(ROOT / rel)
    except OSError:
        return {}


def task_files(tid):
    """Results, handoff and review for one task, as project paths."""
    if not re.fullmatch(r"[A-Z]-\d+", tid):
        return []
    found = []
    for h in sorted((ROOT / "handoffs").glob(f"{tid}-*.md")):
        for o in outputs(fields(f"handoffs/{h.name}").get("output", "")):
            if o and o != ROOT and o.exists():
                found += sorted(files_in(o))[:30]
        found.append(h)
    found += [r for r in [ROOT / f"reviews/{tid}.md"] if r.exists()]
    return list(dict.fromkeys(p.relative_to(ROOT).as_posix() for p in found if may_view(p)))


def may_view(p):
    parts = p.relative_to(ROOT).parts
    return bool(parts) and parts[0] in VIEWABLE and not any(x.startswith(".") or x in SKIP_DIRS for x in parts)


BOARD = Board()


class Handler(BaseHTTPRequestHandler):
    def local(self):
        # Refuses other host names, so a web page elsewhere cannot reach the monitor.
        return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")

    def send(self, body, kind="application/json", code=200):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.local():
            return self.send({"error": "local use only"}, code=403)
        url = urlparse(self.path)
        if url.path == "/":
            return self.send((HERE / "index.html").read_bytes(), "text/html")
        if url.path == "/api/state":
            return self.send(BOARD.state())
        if url.path == "/api/file":
            p = (ROOT / parse_qs(url.query).get("path", [""])[0]).resolve()
            if ROOT not in p.parents or not may_view(p) or not p.is_file():
                return self.send({"error": "File not found."}, code=404)
            data = p.read_bytes()
            if b"\0" in data[:4096]:
                return self.send({"text": "This is not a text file. Open it from the project folder."})
            text = data[:200_000].decode("utf-8", "replace")
            return self.send({"text": text + ("\n\n[Cut at 200 KB]" if len(data) > 200_000 else "")})
        self.send({"error": "not found"}, code=404)

    def do_POST(self):
        # The custom header cannot be sent by another site without permission.
        if not self.local() or self.headers.get("X-Monitor") != "1":
            return self.send({"error": "refused"}, code=403)
        if self.path == "/api/stop":
            (ROOT / "STOP.flag").write_text(f"Stopped from the monitor at {now()}\n", encoding="utf-8")
        elif self.path == "/api/resume":
            (ROOT / "STOP.flag").unlink(missing_ok=True)
        else:
            return self.send({"error": "not found"}, code=404)
        self.send({"ok": True})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is in use. The monitor may already be open at http://127.0.0.1:{PORT}. "
                 f"To use another port: python dashboard/server.py 8770")
    print(f"Agent monitor: http://127.0.0.1:{PORT}   (Ctrl+C to close)")
    if "--no-browser" not in sys.argv:
        Timer(0.5, webbrowser.open, [f"http://127.0.0.1:{PORT}"]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
