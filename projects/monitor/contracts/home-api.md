# Contract: home screen, history and uploads

Adds to `state-api.md`. Same time, token and cost rules. Any failed call answers `{"error": "<what happened and what to do>"}` with a 4xx code, and the page shows that text.

## GET /api/home
`{"now": "<time>", "projects": ["conveyor", "hmi"], "jobs": [JobSummary]}`, newest job first. `_template` is never listed.

**JobSummary:** `{"id": "20261224-100500", "project": "conveyor", "name": "IO list and start-up guide", "started": "<time>", "ended": "<time> or null", "tasks": 8, "retries": 1, "result": "done", "usage": Usage}`
- `result` is `running`, `done`, `blocked` or `stopped`.
- `project` can be null when it is not known.

## GET /api/job?id=<id>
JobSummary fields plus:
| Field | Type | Meaning |
|---|---|---|
| `instruction` | string or null | what started the job |
| `state` | State from `state-api.md` | the job as it ended, with `needs` empty |
| `files` | list of paths | results, handoffs and reviews |
| `approvals` | list of `{"at", "id", "verdict", "action"}` | verdict is APPROVED, REJECTED or USED |
| `brief` | string or null | the final brief, plain text |

## POST calls
All need the header `X-Monitor: 1`, like Stop.
| Call | Body | Answer |
|---|---|---|
| `/api/project` | JSON `{"name": "conveyor"}` | `{"name": "conveyor"}` |
| `/api/upload?project=<p>&name=<file name>` | the file's bytes | `{"path": "projects/<p>/inputs/<saved name>"}` |
| `/api/instruction` | JSON `{"project": "<p>", "text": "...", "files": ["projects/<p>/inputs/<saved name>"]}` | `{"path": "projects/<p>/inputs/job-<date>-<time>.md", "command": "/team-run <p> Follow <path>"}` |

`files` is the list of paths answered by `/api/upload` for this job, or `[]`. The server refuses a path that is not an existing file in that project's `inputs/`. It writes the job file as the instruction text, then a heading `## Files for this job` with one path per line, or `None`. This tells the lead which files belong to this job, because `inputs/` also keeps files from earlier jobs. Added 2026-12-24; the page from T-005 does not send `files` yet.

## Limits, checked by the page and again by the server
- Project name: 1 to 40 letters, digits and dashes.
- File types: pdf, png, jpg, jpeg, csv, txt, md, json, xml, step, stp, cs, xaml, py, js, ts, html, css, sql, st, scl, src, dat, ls, script.
- 50 MB (50,000,000 bytes) for each file. Empty files are refused.
- Instruction: 1 to 20,000 characters.
- A file never replaces another: a repeated name becomes `name-2.pdf`. The page shows the saved name from the answer.
