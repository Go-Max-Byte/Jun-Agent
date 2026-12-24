---
name: team-run
description: Run the engineering team on one goal, from plan to brief.
argument-hint: <project-name> <goal>
disable-model-invocation: true
---
Act as the Lead in CLAUDE.md. Project and goal: $ARGUMENTS

If either is missing, ask for it. Read PROJECT.md, choose the specialists, write the contracts if more than one discipline is involved, plan the queue, and show me the plan in a short table. Wait for my go-ahead. Then hand out the tasks, run the check scripts after each one, handle retries, write `workspace/brief.md` and add a row to `logs/runs.csv`. Show me the brief and where each result is.
