# Agent monitor page

**User:** one person watching the team on a desktop PC, sometimes a phone.
**Main task:** one place to start from: give the team files and an instruction, see what is running, look back at past work.
**What can go wrong:** a missed approval or error, a stale screen, made-up or billed-looking numbers, a file that silently did not upload, a past job mistaken for the live one.

## Screens
The address hash keeps the screen through Back and reload: `#home` (default), `#live`, `#job/<id>`.

| Screen or part | Content |
|---|---|
| Top bar (every screen) | Live headline, Home / Live job switch, live job tokens and est. cost, Stop, approval and decision alerts, "Dry run: sample data". Play, restart and time slider on Live job only |
| Home | New job card, Running now card, History with search, project and result filters |
| New job | Project picker and "+ New", drop area (click, keyboard or drop), file list with size and Remove, instruction, Save. Then saved paths, the command and Copy |
| Live job | Canvas (goal and lead, specialists, checks), side panel, agents not in this job, tasks table, activity |
| Past job | "Past job, read only" bar with date and Back to Home, the same canvas, tasks, full activity, instruction, files, approvals, brief |

## States
| State | What is shown |
|---|---|
| Loading | "Connecting", "Loading history", "Loading the past job". Save disabled until /api/home answers |
| No job | Goal, lead, idle agents, a line on how to start a job |
| Empty history / no match | A line saying which of the two it is |
| Server without /api/home (404) | Home opens, says history and uploads are not available yet, Save disabled, Live job works |
| /api/home fails later | Last list kept, marked out of date |
| Disconnected | "Monitor disconnected", live canvas dimmed, Running now says out of date, last picture kept |
| Past job not found or failed | The reason, Back to Home, Try again |
| File refused | Named with the reason when chosen, not added |
| Upload failed | The file is named with the reason. Instruction and other files stay. Try again sends only what is missing |
| Clipboard not available | The command is selected, "press Ctrl+C" |
| Queue unreadable | The server's `problem` text under the canvas and in the tasks table |
| Stopped | "All agents stopped", moving links stop, button reads "Let agents continue" |
| Node | Working, waiting, failed, blocked, retry, queued, done: each has a word, a mark and a colour |
| Usage | "usage not available" or "no price" instead of a number |
| Narrow (900 px or less) | One column, nodes as a list, Stop fixed in the bottom corner |

## Mock data
In the `logic` block of `index.html`, used when the file is opened directly or with `?demo=1`:
`demoState(seconds)` (the simulated 60 s job), `demoHome()` and `demoJob(id)` (six sample jobs).
The running sample job follows the simulation in Running now and History. Everything is made up:
projects, job names, files, scores, approvals, briefs, models, token rates and prices
(`SAMPLE_PRICES` are not real prices).

In the dry run nothing is uploaded or saved and nothing is requested over the network. Save and
"+ New" only pretend, and the page says so. Upload failures cannot be produced in the dry run.

## Test
`npm --prefix projects/monitor/frontend test` (needs Node). Not yet run: npm is not installed.
The page has not been looked at in a browser by the author.

## Not done
- History, uploads, tokens, resources and models need the T-003 server.
- Chosen files and typed text are lost on reload.
