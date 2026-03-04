---
phase: 01-foundation
plan: 02
subsystem: api
tags: [flask, spa, rest-api, javascript, state-management]

# Dependency graph
requires:
  - phase: 01-foundation-01
    provides: board_store.py with load() and save() for YAML persistence
provides:
  - "Flask app with GET/PUT /api/board endpoints wired to board_store"
  - "SPA shell served at / with index.html, app.js, style.css"
  - "JS state scaffold with loadBoard(), saveBoard(), debouncedSave(), render()"
  - "5 API integration tests covering all endpoints"
  - "Browser auto-open on python app.py"
affects: [02-01, 02-02, api, frontend]

# Tech tracking
tech-stack:
  added: []
  patterns: [full-state-exchange-get-put, spa-catch-all, flask-test-client, debounced-save]

key-files:
  created: [app.py, static/index.html, static/app.js, static/style.css, tests/test_api.py]
  modified: [board_store.py, tests/conftest.py]

key-decisions:
  - "Changed board_store default filepath from BOARD_FILE constant to None sentinel for monkeypatch testability"
  - "Minimal read-only display in Phase 1; full CRUD UI deferred to Phase 2"

patterns-established:
  - "Full-state exchange: GET returns entire board, PUT accepts entire board"
  - "SPA serving: Flask static_folder='static', static_url_path='', send_static_file('index.html')"
  - "JS canonical state: boardState object is the single source of truth, never read state from DOM"
  - "Flask test client fixture: monkeypatch board_store.BOARD_FILE to tmp_path for isolated tests"

requirements-completed: [PERS-01, PERS-02, PERS-03]

# Metrics
duration: 2min
completed: 2026-03-04
---

# Phase 1 Plan 2: Flask App + SPA Shell Summary

**Flask API with GET/PUT board endpoints, SPA shell with vanilla JS state scaffold, debounced save, and 5 integration tests**

## Performance

- **Duration:** 2 min
- **Started:** 2026-03-04T04:27:01Z
- **Completed:** 2026-03-04T04:28:55Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments
- Flask app.py with GET/PUT /api/board endpoints wired to board_store persistence layer
- SPA shell (index.html) served at / with board div, app.js, and style.css
- JS state scaffold with loadBoard, saveBoard, debouncedSave (500ms), and render functions
- 5 API integration tests (14 total with store tests) all passing

## Task Commits

Each task was committed atomically:

1. **Task 1a: API tests (RED)** - `619d48a` (test)
2. **Task 1b: Flask app + SPA shell (GREEN)** - `536bc08` (feat)
3. **Task 2: JS state scaffold + CSS** - `25d31fd` (feat)

_TDD flow: Task 1a created RED tests (ModuleNotFoundError), Task 1b implemented GREEN (all pass)_

## Files Created/Modified
- `app.py` - Flask application with API routes, SPA serving, browser auto-open
- `static/index.html` - SPA shell with board div
- `static/app.js` - JS state scaffold with loadBoard, saveBoard, debouncedSave, render
- `static/style.css` - Board layout CSS with status colors (todo/in_progress/done)
- `tests/test_api.py` - 5 API integration tests
- `tests/conftest.py` - Added Flask test client fixture with monkeypatched board_store
- `board_store.py` - Changed default filepath to None sentinel for testability

## Decisions Made
- Changed board_store.py load/save default filepath from `BOARD_FILE` constant to `None` sentinel -- Python binds default arguments at definition time, so monkeypatching the module attribute would not affect the default. Using `None` with runtime resolution enables test isolation.
- Minimal read-only board display in Phase 1 -- full CRUD UI comes in Phase 2 per the plan.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed board_store default filepath binding for test isolation**
- **Found during:** Task 1 (GREEN phase, test_put_saves_to_disk failing)
- **Issue:** board_store.save() had `filepath=BOARD_FILE` as default parameter, which Python binds at definition time. Monkeypatching `board_store.BOARD_FILE` did not change the default, so PUT saved to `board.yaml` in CWD instead of the tmp_path board_file.
- **Fix:** Changed both `load(filepath=BOARD_FILE)` and `save(data, filepath=BOARD_FILE)` to use `filepath=None` with `if filepath is None: filepath = BOARD_FILE` inside the function body.
- **Files modified:** board_store.py
- **Verification:** All 14 tests pass including test_put_saves_to_disk
- **Committed in:** 536bc08 (Task 1 GREEN commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Essential fix for test isolation. No scope creep. All existing store tests still pass.

## Issues Encountered
None beyond the deviation above.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Flask app serves SPA and exposes board API -- ready for Phase 2 board CRUD
- JS state scaffold provides loadBoard/saveBoard/debouncedSave/render -- ready for Phase 2 UI
- Test infrastructure has both store and API tests -- ready for additional test files
- All Phase 1 success criteria met: server runs, state persists on disk, YAML round-trips safely

## Self-Check: PASSED

All 7 created/modified files verified present on disk. All 3 task commits (619d48a, 536bc08, 25d31fd) verified in git log.

---
*Phase: 01-foundation*
*Completed: 2026-03-04*
