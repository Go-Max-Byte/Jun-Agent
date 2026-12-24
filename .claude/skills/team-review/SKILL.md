---
name: team-review
description: Read the logs and propose up to three improvements to the team.
disable-model-invocation: true
---
Read `logs/runs.csv`, `reviews/`, `approvals/log.md`, `evals/dry-run-report.md` and `workspace/my-edits.md`. If fewer than ten real tasks are logged, tell me it is early and ask whether to continue.

Look for repeated failures, things I keep correcting by hand, slow or often retried steps, and rules that no longer apply. Write `audits/<YYYY-MM-DD>.md` with **at most three** changes, each as: id (C-001 onward) | change | evidence | file | risk. Change nothing yet.

Ask me to answer adopt, skip or later for each. For each one I adopt, one at a time:
1. Copy the current file to `audits/backup/`.
2. Write `approvals/pending.md` with the change id, `tool: Edit` (or Write), and the file as target. Set `file: none`. Wait for `APPROVE <id>`, then make the change in a single call.
3. Run every case again as in the dry-run skill. If any case got worse, request approval to restore the backup.
4. Record what changed, why, and kept or reverted in `CHANGELOG.md`.
