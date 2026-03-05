# Roadmap: SimplePhases

## Overview

SimplePhases delivers a dead-simple visual project board in four phases. Phase 1 establishes the server and persistence layer — the foundation everything else builds on. Phase 2 delivers the first usable board: full column and entry CRUD, click-to-cycle status, drag reorder, and theme toggle. Phase 3 adds data portability (YAML and HTML export/import, new project reset). Phase 4 adapts the board to run as a static GitHub Pages site with no server required.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Foundation** - Flask server + atomic YAML persistence + JS state scaffold
- [x] **Phase 2: Core Board** - Full board interaction: column/entry CRUD, status cycling, drag reorder, theme (completed 2026-03-04)
- [x] **Phase 3: Data Portability** - YAML and HTML export/import, new project reset (completed 2026-03-04)
- [x] **Phase 4: GitHub Pages Mode** - Static site version with no server dependency (completed 2026-03-04)

## Phase Details

### Phase 1: Foundation
**Goal**: The server runs, serves the SPA shell, and safely reads/writes the YAML board file
**Depends on**: Nothing (first phase)
**Requirements**: PERS-01, PERS-02, PERS-03
**Success Criteria** (what must be TRUE):
  1. Running `python app.py` starts a server and opens the board in the browser
  2. The board state survives a server restart (data is on disk, not in memory)
  3. The YAML file is human-readable and round-trips without corrupting "yes", "no", "null", or similar strings
**Plans:** 2 plans

Plans:
- [x] 01-01-PLAN.md — TDD board_store.py: atomic YAML persistence with round-trip fidelity tests
- [x] 01-02-PLAN.md — Flask app with API routes, SPA shell, and JS state scaffold

### Phase 2: Core Board
**Goal**: Users can manage a full project board — columns, entries, statuses, drag reorder, and dark mode
**Depends on**: Phase 1
**Requirements**: BOARD-01, BOARD-02, BOARD-03, BOARD-04, BOARD-05, BOARD-06, BOARD-07, BOARD-08, STAT-01, STAT-02, STAT-03, THME-01, THME-02
**Success Criteria** (what must be TRUE):
  1. User can add, rename, reorder, and delete columns on the board
  2. User can add, edit inline, reorder by drag, and delete entries within any column
  3. Clicking an entry cycles its color through To Do (gray), In Progress (blue/yellow), and Done (green)
  4. A legend in the interface identifies what each status color means
  5. User can switch between light, dark, and system theme and the preference persists after a page reload
**Plans:** 2/2 plans complete

Plans:
- [x] 02-01-PLAN.md — API round-trip tests for CRUD data shapes, HTML structure updates (SortableJS CDN, theme script), CSS theming system with custom properties
- [x] 02-02-PLAN.md — Interactive app.js: column/entry CRUD, contenteditable editing, SortableJS drag reorder, status cycling, theme toggle, legend, HTML content tests

### Phase 3: Data Portability
**Goal**: Users can export, import, and reset their board without losing work
**Depends on**: Phase 2
**Requirements**: DATA-01, DATA-02, DATA-03, DATA-04
**Success Criteria** (what must be TRUE):
  1. User can download the current board as a YAML file that opens correctly in a text editor
  2. User can upload a previously saved YAML file and the board restores to its saved state
  3. User can download a standalone HTML snapshot of the board that renders correctly in a browser with no server
  4. User can start a new blank project (with a confirmation prompt) without restarting the server
**Plans:** 2/2 plans complete

Plans:
- [x] 03-01-PLAN.md — TDD server endpoints: YAML download, HTML snapshot download, YAML upload with validation
- [x] 03-02-PLAN.md — Client-side UI: toolbar buttons for download, upload, and new project reset

### Phase 4: GitHub Pages Mode
**Goal**: The board runs as a fully functional static site on GitHub Pages with no server
**Depends on**: Phase 3
**Requirements**: GHPG-01, GHPG-02, GHPG-03, GHPG-04, GHPG-05, GHPG-06
**Success Criteria** (what must be TRUE):
  1. The board UI loads and functions identically on GitHub Pages as on the local server
  2. User can upload a YAML file in the GitHub Pages version to load a project into the in-memory board
  3. User can download the current board as YAML from the GitHub Pages version
  4. User can download an HTML snapshot from the GitHub Pages version
  5. The GitHub Pages version shows a clear indicator that there is no auto-save (board is in-memory only)
**Plans:** 2/2 plans complete

Plans:
- [x] 04-01-PLAN.md — Tests + STATIC_MODE branches in app.js for all server-dependent functions, banner CSS
- [x] 04-02-PLAN.md — docs/ directory with index.html (STATIC_MODE=true + js-yaml CDN), file copies, end-to-end verification

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Foundation | 2/2 | Complete | 2026-03-04 |
| 2. Core Board | 2/2 | Complete   | 2026-03-04 |
| 3. Data Portability | 2/2 | Complete | 2026-03-04 |
| 4. GitHub Pages Mode | 2/2 | Complete | 2026-03-04 |
