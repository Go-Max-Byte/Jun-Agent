# Agent monitor redesign: build plan

**Goal:** A dark node canvas showing the current job, what each agent is doing and what it uses.
**Architecture:** One HTML page draws whatever `/api/state` returns. The same page has a built-in simulated job, so it can be seen without the server. The Python server builds that state from the event log, the queue and Claude Code's token records.
**Tech stack:** Plain HTML, CSS and JavaScript; Python 3.9 standard library.
**Spec:** `workspace/monitor-redesign-design.md`. **Contract:** `projects/monitor/contracts/state-api.md`.
**How it runs:** by the agent team under `CLAUDE.md`. The folder is not a git repository, so there are no commits.

## Global constraints
- No installs, no internet fonts, scripts or images.
- `dashboard/`, `scripts/` and `config/` are not edited. Drafts live in `projects/monitor/`.
- Colour is never the only sign of a state. Every value shows its unit.
- Cost is always labelled "est.". Simulated data is always labelled as sample data.
- No conversation text from session records reaches the page.

## Review focus
1. A very long file name or command: cut with "...", full text in the details panel.
2. A task that lists a dependency not in the queue: still drawn, no crash.
3. An agent the page has never heard of: drawn with its id.
4. Server stops while the page is open: says the screen is out of date, keeps the last picture.
5. Text containing HTML: shown as text.

## T-001 Page and simulated job (frontend)
**Creates** in `projects/monitor/frontend/`: `index.html`, `logic.test.js`, `package.json` (test script `node --test`, no dependencies), `UI-NOTES.md`.

**Produces**, in one `<script id="logic">` block that does not touch the page, so Node can test it:
- `layout(tasks) -> {nodes: [{id, x, y, w, h}], links: [{from, to, gate}], width, height}`
- `demoState(seconds) -> state` in the contract's shape
- `fmtTokens(n) -> string` (`950`, `12.4k`, `1.2M`), `fmtCost(usage) -> string` (`est. $1.23`, `no price`, `usage not available`)

- [ ] Write failing tests:
  - `layout`: eight tasks give eight nodes and no two rectangles overlap; a dependent node's `x` is greater than its dependency's; an unknown dependency gives no link and no error; an empty list works
  - `demoState`: across the run, every value of `state` appears; at least one `retry` gate, one approval in `needs`; ends with every task done or blocked; each state has all contract fields
  - formats: the exact strings above
- [ ] Run `npm --prefix projects/monitor/frontend test`: they fail
- [ ] Build the logic, then run again: they pass
- [ ] Build the page as in the design's Layout and "What a node shows" sections
- [ ] Simulated job: about 60 seconds, eight tasks. Runs when the file is opened directly or with `?demo=1`. Shows a fixed "Dry run: sample data" label with Play/Pause, Restart and a time slider. Stop works on the simulation only
- [ ] Write `UI-NOTES.md`

## T-002 Review of T-001 (reviewer)
Scores `projects/monitor/frontend/` against the rubric, the contract and Review focus.

**Stop here: the user looks at the dry run and asks for changes before the server is built.**

## T-003 Server, tokens and cost (backend)
**Creates** in `projects/monitor/backend/`: `server.py` and `common.py` (drafts based on the live ones), `usage.py`, `prices.json`, `test_monitor.py`.

**Produces** in `usage.py`:
- `read_usage(path, prices) -> dict`: one session record file to Usage, plus `models: list[str]`
- `find_records(session, run, home) -> Path | None`: `run == "main"` is `<session>.jsonl`, otherwise `<session>/subagents/agent-<run>.jsonl`, under `home/.claude/projects/*/`
- `add(*usages) -> dict`: sums them; cost is null if any part has no price

- [ ] Write failing tests:
  - one message id on three lines is counted once
  - an unknown model gives tokens and `cost` null
  - a missing file, a half-written last line and a non-JSON line do not raise
  - `session` or `run` containing `..` or a slash returns None
  - a record containing the text `SECRET-TEXT` never puts it in the state
  - `column`, `state` and `gate` follow the contract
  - a request with another Host header still gets 403, and stop without `X-Monitor` still gets 403
- [ ] Run `python -m pytest projects/monitor/backend`: they fail
- [ ] Build it, then run again: they pass
- [ ] Only new lines are read on each request, so a long session stays quick
- [ ] `prices.json` holds the source page and date of each price. The researcher supplies them as a separate task when this part starts

## T-004 Review of T-003 (reviewer)
Scores `projects/monitor/backend/` the same way, and checks that stop protection is unchanged.

## T-005 Home screen, history and uploads with sample data (frontend)
Spec: `workspace/monitor-home-design.md`. Contract: `projects/monitor/contracts/home-api.md`. Added 2026-12-24, runs before T-003.

**Changes** in `projects/monitor/frontend/`: `index.html`, `logic.test.js`, `UI-NOTES.md`.

**Produces** in the `logic` block:
- `demoHome() -> /api/home answer`, `demoJob(id) -> /api/job answer or null`
- `checkFile(name, bytes) -> string | null`: null when allowed, else the reason
- `checkProject(name) -> string | null`
- `filterJobs(jobs, {text, project, result}) -> jobs`

- [ ] Write failing tests:
  - `demoHome`: at least six jobs, newest first, every `result` present, at least two projects
  - `demoJob`: every sample job opens, has all contract fields, and its task count and token total match its summary; an unknown id gives null
  - `checkFile`: `drawing.PDF` allowed; `tool.exe`, `files.zip`, `noextension`, 0 bytes and 50,000,001 bytes refused; 50,000,000 bytes allowed
  - `checkProject`: `my-hmi` allowed; empty, `my hmi`, `../x` and 41 characters refused
  - `filterJobs`: text ignores upper and lower case and matches name and project; filters combine; no match gives an empty list
- [ ] Build it. Home is the first screen; Live job keeps everything from T-001
- [ ] Past jobs open in the same canvas, read only, clearly marked as a past job, with a way back to Home
- [ ] In the dry run, uploads and instructions are only pretended: nothing is saved, and the page says so
- [ ] Every T-001 test still passes

**Still to do in T-005** (when Node.js is available, together with the user's changes):
- [ ] `saveJob` calls `api.instruction(project, text, files)` with the saved paths, and the page sends them as `files`. Test: a job with two files passes both saved paths; a job with none passes `[]`
- [ ] Run all T-001 and T-005 tests, then update both handoffs

## T-006 Review of T-005 (reviewer)
Same as T-002, for the home screen.

## Added to T-003 by the home screen
The server also provides `home-api.md`, with tests that an upload cannot leave `inputs/`, replace a file, exceed the limit, use a refused type, or come from another website; and that a finished job still opens after a new job has replaced the queue. Job copies are written by `log_event.py`, so its draft is part of T-003.

## Putting it live (you)
Copy the approved files over the live ones after saving a copy of the old ones, then run `start-monitor.bat`. Exact steps come with the final brief.
