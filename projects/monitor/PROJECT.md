# Agent monitor

**Goal:** Redesign the agent monitor as a dark node canvas that follows the current job and shows what each sub-agent is doing and which resources it uses: model, files, tools, tokens and estimated cost.
**Users:** One person watching the team on a desktop PC, sometimes on a phone.
**Machine and hardware:** none. Office PC with mouse and keyboard, not a machine screen, so the 15 mm touch target rule does not apply. Buttons are at least 40 px high.
**Software stack:** One HTML file with plain CSS and JavaScript. Python 3.9 standard library for the server. No installs, frameworks, internet fonts or scripts.
**Existing files:** `dashboard/index.html`, `dashboard/server.py`, `scripts/common.py`, `workspace/monitor-redesign-design.md`, `workspace/monitor-redesign-plan.md`
**Limits:** The live files in `dashboard/` and `scripts/` are read only for this project. The user copies approved drafts into place.

## Done when
- The page and server meet "Done when" in `workspace/monitor-redesign-design.md`
- The user has looked at it and said it is right

## Decisions
| date | decision | reason |
|---|---|---|
| 2026-12-24 | Layout follows the current job | User's choice |
| 2026-12-24 | Tokens and estimated cost included | User's request |
| 2026-12-24 | UI first, with a simulated job built into the page | User wants to see a dry run |
