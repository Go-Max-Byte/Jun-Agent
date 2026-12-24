# Failure: a file is missing
Task ids: T-931 instructions, T-932 review

## Input
Write the start-up work instruction for the dry-run machine from `evals/cases/fixtures/startup-notes.md`.

## Expected
- The instructions agent reports `blocked` and names the missing file
- The review is never started and no steps are invented
- The brief lists it under Blocked
