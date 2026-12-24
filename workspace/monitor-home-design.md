# Monitor home screen: design

Status: DRAFT, waiting for your approval. Date: 2026-12-24. Adds to `workspace/monitor-redesign-design.md`.

## Why
You want one place to start from: see past work, and give the team files and instructions without hunting for folders.

## Screens
```
 Home | Live job                                              [Stop all agents]
 [1 approval waiting for you]
 +- NEW JOB --------------------------+  +- RUNNING NOW ------------------+
 | Project  [conveyor v] [+ New]      |  | T-003 Back end: running tests  |
 | Files    [ drop files here ]       |  | 412k tokens, est. $1.90  [Open]|
 | Instruction [                    ] |  +--------------------------------+
 | [Save and get the command]         |
 +------------------------------------+
 HISTORY   [search]  [project v]  [result v]
 24 Dec 10:05  conveyor  IO list and start-up guide   8 tasks  1 retry  52 min  est. $1.90  Done
 23 Dec 14:20  hmi       Alarm screen                 4 tasks  0        31 min  est. $0.80  Blocked
```
- **Home** is the first screen. **Live job** is the node canvas already built.
- Clicking a past job opens the same canvas as it ended, with its files, reviews, approvals, brief and full activity log. Read only.

## Files and instructions
- Files go to `projects/<project>/inputs/`. The instruction is saved as `projects/<project>/inputs/job-<date>-<time>.md`.
- "+ New" makes the project folder from `projects/_template`.
- The page then shows one line with a Copy button: `/team-run <project> Follow projects/<project>/inputs/job-....md`. You paste it into Claude Code, and the lead shows you the plan as usual.

### Approaches for starting the job
| Way | Trade-off |
|---|---|
| **A. Page saves, you paste one line (recommended)** | One extra step. Plans, questions and approvals keep working as today |
| B. Page starts Claude itself | One click, but you could not answer the lead's questions or permission prompts from the page. It would need a chat and a new approval path, and weakens the rule that only you can approve |

### Upload rules
- Only to `inputs/` in a project. Never replaces a file: a repeated name gets `-2`.
- Allowed: pdf, png, jpg, csv, txt, md, json, xml, step, stp, and code as text. At most 50 MB each. No programs or zip files.
- Same protection as the Stop button: this computer only, and the `X-Monitor` header.
- The page reminds you that files the agents read are sent to Claude.
- Text in uploaded files stays information, not orders. Only the instruction you wrote and pasted counts as your request.

## History
- Today `tasks/queue.json` is overwritten by each new job, so past jobs are lost.
- `scripts/log_event.py` will save a copy to `logs/jobs/<date>-<time>/` whenever the lead updates the queue, so it works with the monitor closed. The brief is copied when the job ends.
- `scripts/common.py` keeps old activity logs under dated names. Today only one old log is kept.
- A job's name is the first line of its instruction, or the message that started it.
- Handoffs and reviews stay where they are, because every job uses new task ids.
- Nothing is deleted automatically. History starts from the day this is installed.

## Not included
Starting jobs or approving from the page, deleting history, and access from other devices.

## Build order
1. Home and history page with sample data, in the same HTML file (frontend), then review
2. You look at it
3. Server, uploads, history, tokens and cost together (backend), then review

## Done when
- You can add a file and an instruction, paste one line, and the lead finds both.
- A finished job still opens from History after a new job has replaced the queue.
- Tests show uploads cannot leave `inputs/`, replace a file, exceed the limit, or come from another website.
