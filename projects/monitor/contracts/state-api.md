# Contract: GET /api/state

The page asks once a second. Times are ISO 8601 with offset. Token counts are whole numbers. Cost is US dollars.

## Kept exactly as in today's `dashboard/server.py`
`now`, `stopped`, `started`, `problem`, `needs`, `feed`, `agents`, and in each task `id`, `owner`, `input`, `done_when`, `depends_on`, `status`, `retries`, `files`.
`GET /api/file?path=`, `POST /api/stop` and `POST /api/resume` (header `X-Monitor: 1`) do not change.

## Added to each item in `tasks`
| Field | Type | Meaning |
|---|---|---|
| `kind` | `"work"` or `"review"` | review when the owner is `reviewer` |
| `column` | int from 0 | 0 with no dependencies, else 1 + the largest column it depends on |
| `state` | `working`, `waiting`, `failed`, `blocked`, `retry`, `queued`, `done` | what the node shows |
| `gate` | `pass`, `retry`, `pending` | label on links leaving this task |
| `action` | string or null | what it is doing now, or did last |
| `since`, `at` | time or null | start of this run, last activity |
| `uses` | list of Use | newest first, no repeats |
| `usage` | Usage | all runs of this task |

`state`, first match wins: `blocked` if the task status is blocked; `waiting` or `working` from the live run; `done`, `retry` from the task status; `failed` if its last run ended in an error; else `queued`.
`gate`: `retry` if the status is retry; `pass` if the status is done; else `pending`.

## Added at the top level
- `lead`: `{state, action, since, at, uses, usage}`, same meanings as above
- `job`: `{usage}`, the lead plus all tasks

## Use
`{"kind": "read", "label": "projects/hmi/PROJECT.md", "at": "<time>"}`
`kind` is one of `model`, `read`, `write`, `command`, `search`, `web`, `skill`. `label` is plain text, at most 240 characters.

## Usage
`{"available": true, "input": 0, "output": 0, "cache_write": 0, "cache_read": 0, "total": 0, "cost": 1.23}`
- `total` is the sum of the four counts.
- `cost` is null when a model has no price. The page then shows "no price".
- `available: false`: the counts are 0, `cost` is null, and the page shows "usage not available".
- The page always writes cost as `est. $1.23`.

## Rules
- The page inserts every value as text, never as HTML.
- An agent the page does not know is shown by its id with a capital first letter.
- The response never contains conversation text from the session records. `feed` keeps what it has today.
