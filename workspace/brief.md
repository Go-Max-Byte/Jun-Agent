# Brief

Goal: redesign the agent monitor and add a home screen (`projects/monitor`). 2026-12-24.

## Done
- Designs approved: `workspace/monitor-redesign-design.md`, `workspace/monitor-home-design.md`
- Build plan: `workspace/monitor-redesign-plan.md`
- Page written with sample data: home screen, history, uploads and the 60 second simulated job, in `projects/monitor/frontend/index.html`. NOT tested, NOT reviewed, NOT seen in a browser by the team

## Blocked
- T-001 and T-005: their tests need Node.js, and `npm` was not found on this computer
- T-002 and T-006 (reviews of the page): wait for those tests
- T-003 and T-004 (real uploads, history, tokens and cost, and their review): wait for the page to pass

## Needs your decision
- Install Node.js so the page's tests can run?
- Does the page look right? What should change?
