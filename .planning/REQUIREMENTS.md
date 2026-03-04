# Requirements: SimplePhases

**Defined:** 2026-03-03
**Core Value:** Dead-simple visual project tracking that saves to a human-readable YAML file — no database, no accounts, no complexity.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Board Structure

- [x] **BOARD-01**: User can add a new column via "+" button
- [x] **BOARD-02**: User can name/rename a column by editing its header
- [x] **BOARD-03**: User can delete a column (with confirmation)
- [x] **BOARD-04**: User can reorder columns left/right via arrow buttons
- [x] **BOARD-05**: User can add a new entry to any column
- [x] **BOARD-06**: User can edit entry text inline
- [x] **BOARD-07**: User can delete an entry
- [x] **BOARD-08**: User can drag-to-reorder entries within a column

### Status

- [x] **STAT-01**: User can click an entry to cycle its color through 3 statuses: To Do → In Progress → Done
- [x] **STAT-02**: Status colors are visually distinct (neutral/gray, blue/yellow, green)
- [x] **STAT-03**: A legend/tools section shows what each color means

### Persistence

- [x] **PERS-01**: Board state auto-saves to a YAML file on every change (debounced)
- [x] **PERS-02**: YAML file uses human-readable structure (columns → entries with text and status)
- [x] **PERS-03**: Server loads existing YAML file on startup if present

### Data Portability

- [x] **DATA-01**: User can download current board as a YAML file
- [x] **DATA-02**: User can download current board as a standalone HTML snapshot
- [x] **DATA-03**: User can upload a YAML file to load/restore a project
- [x] **DATA-04**: User can start a new blank project (resets board)

### Theme

- [x] **THME-01**: User can toggle between light, dark, and system theme
- [x] **THME-02**: Theme preference persists across sessions (localStorage)

### GitHub Pages Mode

- [x] **GHPG-01**: App can run as a static site (no server) on GitHub Pages
- [x] **GHPG-02**: GH Pages version uses same board UI as server version
- [x] **GHPG-03**: GH Pages version supports YAML upload to load a project
- [x] **GHPG-04**: GH Pages version supports YAML download to save a project
- [x] **GHPG-05**: GH Pages version does NOT auto-save (board is in-memory only)
- [x] **GHPG-06**: GH Pages version supports HTML snapshot download

## v2 Requirements

### Enhanced Interaction

- **ENHI-01**: Undo/redo for accidental deletes and status changes (Ctrl+Z)
- **ENHI-02**: Move entries between columns
- **ENHI-03**: Entry notes/description field (expandable)

### GitHub Pages Enhanced

- **GHPE-01**: Optional localStorage persistence for GH Pages mode
- **GHPE-02**: PWA support for offline use

## Out of Scope

| Feature | Reason |
|---------|--------|
| Multi-user / collaboration | Single-user tool, no sync complexity |
| Database backend | YAML file is the persistence layer |
| Authentication / login | No users, no auth |
| Mobile native app | Web only |
| Real-time sync | Single user, no need |
| Due dates / deadlines | Keeps entries simple (text + status only) |
| Subtasks / checklists | Adds complexity counter to core value |
| OAuth / SSO | No auth system at all |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| BOARD-01 | Phase 2 | Complete |
| BOARD-02 | Phase 2 | Complete |
| BOARD-03 | Phase 2 | Complete |
| BOARD-04 | Phase 2 | Complete |
| BOARD-05 | Phase 2 | Complete |
| BOARD-06 | Phase 2 | Complete |
| BOARD-07 | Phase 2 | Complete |
| BOARD-08 | Phase 2 | Complete |
| STAT-01 | Phase 2 | Complete |
| STAT-02 | Phase 2 | Complete |
| STAT-03 | Phase 2 | Complete |
| PERS-01 | Phase 1 | Complete |
| PERS-02 | Phase 1 | Complete |
| PERS-03 | Phase 1 | Complete |
| DATA-01 | Phase 3 | Complete |
| DATA-02 | Phase 3 | Complete |
| DATA-03 | Phase 3 | Complete |
| DATA-04 | Phase 3 | Complete |
| THME-01 | Phase 2 | Complete |
| THME-02 | Phase 2 | Complete |
| GHPG-01 | Phase 4 | Complete |
| GHPG-02 | Phase 4 | Complete |
| GHPG-03 | Phase 4 | Complete |
| GHPG-04 | Phase 4 | Complete |
| GHPG-05 | Phase 4 | Complete |
| GHPG-06 | Phase 4 | Complete |

**Coverage:**
- v1 requirements: 26 total
- Mapped to phases: 26
- Unmapped: 0

---
*Requirements defined: 2026-03-03*
*Last updated: 2026-03-03 after roadmap creation*
