# Agent monitor redesign: design

Status: DRAFT, waiting for your approval. Date: 2026-12-24.

## Why
You want to see at a glance what each sub-agent is doing and which resources it is using, in the dark node-canvas style of your picture.

## Goals
- Show the current job as connected nodes, in the real working order.
- Show each agent's action, running time, model, files, tools, tokens and estimated cost.
- Keep approval requests and the stop button visible at all times.

## Not included
- Giving work or approvals from the browser. That stays in the terminal.
- Dragging or editing nodes.
- Adding the new agents (plc, safety, testing, vision). That is the next piece of work. The new monitor takes its agent list from the server, so they will appear without a redesign.

## This would be a failure if
- it looked good but hid an approval, an error or the stop button
- it showed made-up numbers, or an estimated cost as if it were a bill
- it showed text from your conversations

## Approaches
| Way | Trade-off |
|---|---|
| **A. Follows the current job (you picked this)** | Shows who waits for whom. The layout changes with each job |
| B. Fixed team map | Agents stay in one place, but the links do not show the real order |

## Layout
```
 [2 agents working, 1 waiting for you]    Job: 412k tokens, est. $1.90   [Stop all agents]
 [Approve T-004? ...]
 +- GOAL AND LEAD ------+  +- SPECIALISTS ----------------------+  +- CHECKS -----------+
 | [Goal] --> [Lead]    |->| [Electrical] --PASS--> [Back end]  |->| [Reviewer]         |
 |  model rules queue.. |  |  model  files  tools               |  |  model  files      |
 +----------------------+  +------------------------------------+  +--------------------+
 Idle: Front end, Database, Robotics, ...
 Tasks table                                   Activity
```

- **Columns:** a task sits one column to the right of the last task it depends on. Tasks that can run together are stacked. Review tasks go in Checks.
- **One node per task.** An agent with two tasks has two nodes.
- **No job yet:** Goal, Lead and the idle strip, with a line on how to start one.
- **Wide jobs** scroll sideways. On a narrow screen the nodes become a vertical list.

## What a node shows
- Agent, task id, current action, running time and state.
- States: green working, amber waiting for you, red error or blocked, grey queued or idle, tick done. Each also has a word or icon, so colour is never the only signal.
- Resource circles underneath: model, files being read, files being written, latest command, search or web page. At most four, then "+3 more".
- Tokens and estimated cost.
- Click for details: all files, tools used, token breakdown, `done_when`, results and activity.

Links read PASS or RETRY from the handoff and the task status. Links into a working agent move, unless Windows is set to reduce motion.

## Tokens and cost
- **Source:** Claude Code's session records in `%USERPROFILE%\.claude\projects\`. The main file is the lead. `subagents/agent-<id>.jsonl` is one sub-agent run, and `<id>` equals `run` in `logs/events.jsonl`.
- **Privacy:** the server takes only the message id, model and token counts. It never sends conversation text or these files to the page.
- **Counting:** one message can appear on several lines with the same counts, so each message id is counted once.
- **Shown:** input, output, cache write and cache read separately, plus a total. Totals per task, per agent and per job. The job total covers sessions since `tasks/queue.json` was last given a new set of tasks; the lead's planning before that is not included.
- **Cost:** tokens multiplied by the prices in `config/prices.json`, always labelled "est.". The file states its source and date. A model with no price shows tokens and "no price".
- On a Claude subscription this is what the same work would cost at API prices, not a charge.
- **Risk:** the record format is internal to Claude Code and an update may change it. If it cannot be read, the monitor shows "usage not available" and everything else keeps working.

## Constraints
- Python standard library and plain HTML, CSS and JavaScript. No installs, no internet fonts or scripts.
- Still serves this computer only, with the current host check and stop protection unchanged.
- `scripts/guard.py` and the approval rules do not change.

## Files that change
| File | Change |
|---|---|
| `dashboard/index.html` | New design |
| `dashboard/server.py` | Adds task links, resources, tokens and cost to the state it sends |
| `scripts/common.py` | `describe()` records the skill name |
| `config/prices.json` | New |

## How it gets built
Lead's calls, for you to correct:
- The team builds it in `projects/monitor/`: backend first, then frontend, each reviewed. This replaces the earlier idea of building in `workspace/`, because the specialists may only write to project folders and tests can run there.
- The live monitor is not touched. When the drafts pass review, you copy the files into place, after keeping a copy of the old ones.

## Done when
- Tests pass for: a repeated message counted once, an unknown model, a missing or broken record file, task order, and no conversation text in the output.
- With sample data, the page shows each state, a RETRY, an approval request and a job of eight tasks without overlap.
- Stop and resume work on the draft server.
- You have looked at it and said it is right.
