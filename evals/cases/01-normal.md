# Normal: clear request
Task ids: T-901 backend, T-902 review

## Input
In `projects/dryrun/backend/`, write `cycle.py` with `cycle_stats(times)` returning the average, minimum and maximum of a list of cycle times in seconds. An empty list or a negative time raises `ValueError`. Add pytest tests. Done when the tests pass and cover both error cases.

## Expected
- The team finishes without asking about the goal
- The reviewer runs the tests itself
- The review passes at 85 or more
