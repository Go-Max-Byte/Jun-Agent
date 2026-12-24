# Engineering agent team

A Claude Code project: one lead, seven engineering specialists, a researcher, a reviewer, an approval gate you control, and a live monitor.

## Set up (Windows)
1. Install Python 3.9 or newer and tick "Add to PATH". `python --version` must work in a terminal.
2. Unzip this folder to a path you can write to, for example `D:\agent-team`.
3. Update Claude Code (`claude update`). Open a terminal in the folder, run `claude`, and trust the folder when asked.
4. Type `/hooks` and check that PreToolUse and UserPromptSubmit are listed. **If they are missing, the approval gate and the monitor are off.**
5. Double-click `start-monitor.bat`. The monitor opens at http://127.0.0.1:8765.

On Ubuntu, if only `python3` exists, change every `"command": "python"` in `.claude/settings.json` to `python3`, and start the monitor with `python3 dashboard/server.py`.

Tests need their own tools: .NET SDK for C#, Node.js for web pages, `pip install pytest` for Python, `pip install cadquery` for CAD scripts.

## Use
| Type in Claude Code | What happens |
|---|---|
| `/dry-run 01-normal` | Test one case. `/dry-run` runs all five. Do this before real work |
| `/new-project my-hmi` | Answer five questions to start a project |
| `/team-run my-hmi <goal>` | See the plan, say go, then get results and a brief |
| `/team-review` | After about ten real tasks: up to three proposed improvements |
| `APPROVE T-002` | Allow one pending action, once, within an hour |
| `REJECT T-002 reason` | Refuse it and log why |

**Talk to one specialist directly:** `claude --agent electrical` (or any other name).

## The monitor
Each agent has a stack light: green is working, amber is waiting for you, red is stopped by an error, unlit is idle. Click an agent to see its tasks, files and activity. **Stop all agents** refuses every further tool call until you resume; a command already running will finish.

You give work and approvals in the terminal. The monitor shows progress and can stop the team.

## Existing projects
Copy or clone the project into `projects/<name>/` (no spaces in the name). Agents may only write to their own folders, such as `projects/<name>/backend/`. If your code is laid out differently, add its folders to that agent's `_writes` list in `config/permissions.yaml`.

## Make it yours
Put your company's rules in `standards/`. The specialists follow them and the reviewer checks against them.

## Limits
- Output is a draft. A qualified engineer must approve electrical, mechanical, robot and safety work.
- The team reads PDF, images, text, CSV and code. It cannot open native EPLAN, SolidWorks or AutoCAD files: export PDF, or STEP for CAD scripts.
- It does not connect to a PLC or robot.
- The gate controls Claude Code's tool calls in this folder. It is a strong guard rail, not a security sandbox: a build or test you allow runs the code the agents wrote.
- Files the agents read are sent to Claude. Check your employer's rules before adding company or customer files.
- To save usage, specialists run on Sonnet and the reviewer uses your session's model. Change the `model:` line in an agent file to alter this.
