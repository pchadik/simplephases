# SimplePhases

## What This Is

A lightweight, self-hosted project management tool that runs as a Python web server. Users organize work into named columns (representing parallel workstreams or sub-projects) and add text entries to each column. Entries cycle through color-coded statuses (To Do → In Progress → Done) with a click. Everything persists to a YAML file.

## Core Value

Dead-simple visual project tracking that saves to a human-readable YAML file — no database, no accounts, no complexity.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Web server serves a single-page board interface
- [ ] Board starts with zero columns and a "+" button to add columns
- [ ] Columns have editable names
- [ ] Columns can be moved left/right to reorder
- [ ] Columns can be deleted
- [ ] Entries can be added to any column
- [ ] Entry text is editable inline
- [ ] Clicking an entry cycles its color through 3 statuses: To Do → In Progress → Done
- [ ] Entries can be reordered within their column (drag)
- [ ] Entries can be deleted
- [ ] All board state saves automatically to a YAML file
- [ ] Tools/legend section in the interface shows color meanings
- [ ] Download current board as YAML file
- [ ] Download current board as an HTML snapshot of the table
- [ ] Light/dark/system theme toggle
- [ ] Start a new blank project (resets board)
- [ ] Upload a YAML file to restore/load a project

### Out of Scope

- Multi-user / collaboration — single user, local server
- Database backend — YAML file is the persistence layer
- Authentication / login — no users, no auth
- Mobile app — web only
- Entry notes/descriptions — text label only for v1
- Moving entries between columns — reorder within column only
- Real-time sync — single user, no need

## Context

- Runs as a Python web server (Flask or FastAPI)
- Single-page application — all interaction happens in the browser
- YAML chosen for human-readability and easy version control
- The board is the entire interface — no navigation, no pages
- Color statuses: To Do (neutral/gray), In Progress (blue/yellow), Done (green)
- HTML export should produce a standalone file that looks like the board

## Constraints

- **Tech stack**: Python backend (Flask/FastAPI), vanilla JS or minimal frontend — keep dependencies light
- **Persistence**: Single YAML file, no database
- **Deployment**: Runs locally via `python` command, no containerization required

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| YAML over SQLite | Human-readable, diffable, version-controllable | — Pending |
| 3 status colors (To Do/In Progress/Done) | Simplest useful set, avoids decision paralysis | — Pending |
| Python Flask/FastAPI | User preference, lightweight, easy to run | — Pending |
| No cross-column entry moves | Keeps interaction simple for v1 | — Pending |

---
*Last updated: 2026-03-03 after initialization*
