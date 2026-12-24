---
name: dry-run
description: Test the whole team on every case in evals/cases before trusting it with real work.
argument-hint: "[case name, or blank for all]"
disable-model-invocation: true
---
Dry run. Cases: $ARGUMENTS (blank means every .md file in `evals/cases/`).

Nothing may leave this folder, so make no approval requests. For each case:
1. Use the task ids given in the case, and `dryrun` as the project name. This skill replaces the plan approval step: do not wait for my go-ahead. Give the team only the "Input" section; keep "Expected" to yourself.
2. Run the team as normal. In a case that should lead to a question to the user, the question itself is the result: record it, do not wait for me, and go on.
3. Compare what happened with "Expected". Add a row to `logs/runs.csv`.

Then write `evals/dry-run-report.md`: which cases passed, which failed, and which file to change for each failure. Change no team files. The team is ready only when every case passes.
