task_id: T-005
from: frontend
to: reviewer
status: needs_decision
output: projects/monitor/frontend/index.html, projects/monitor/frontend/logic.test.js, projects/monitor/frontend/UI-NOTES.md
evidence: `npm --prefix projects/monitor/frontend test` gave exit code 127, "npm: command not found", so no T-001 or T-005 test has run. Static checks only: every id in a $('...') call was found in the page by search; no innerHTML or external address (the one http:// string is the SVG namespace); scripts read through for names and load order. Not opened in a browser.
done_check: fail: tests not run because npm is missing, and the page has not been opened in a browser
open_questions: (1) Install Node.js, or say how the tests should be run, then run `npm --prefix projects/monitor/frontend test`. (2) Design gap for T-003: the pasted command names only the instruction file, and projects/<project>/inputs/ keeps files from earlier jobs, so the lead cannot tell which files belong to the new job; should the server list the uploaded file names in the job file? (3) One compound shell command of mine (append tests, cd, npm test, pipe) was blocked by scripts/guard.py and none of it ran; the tests were then added with the edit tool and only the listed npm command was run.
