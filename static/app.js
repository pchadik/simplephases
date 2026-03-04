/* SimplePhases - JS state scaffold
 *
 * Canonical board state lives in boardState. All rendering reads from it.
 * loadBoard() fetches from server, render() updates the DOM.
 * debouncedSave() is exposed on window for Phase 2 mutation handlers.
 */

let boardState = { columns: [] };
let saveTimeout = null;

async function loadBoard() {
    const resp = await fetch('/api/board');
    boardState = await resp.json();
    render();
}

async function saveBoard() {
    await fetch('/api/board', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(boardState),
    });
}

function debouncedSave() {
    if (saveTimeout) {
        clearTimeout(saveTimeout);
    }
    saveTimeout = setTimeout(saveBoard, 500);
}

function render() {
    const board = document.getElementById('board');
    board.innerHTML = '';

    if (!boardState.columns || boardState.columns.length === 0) {
        const msg = document.createElement('p');
        msg.className = 'empty-message';
        msg.textContent = 'Board is empty. Columns and entries will appear here.';
        board.appendChild(msg);
        return;
    }

    boardState.columns.forEach(function(col) {
        var section = document.createElement('section');
        section.className = 'column';

        var heading = document.createElement('h3');
        heading.textContent = col.name;
        section.appendChild(heading);

        (col.entries || []).forEach(function(entry) {
            var p = document.createElement('p');
            p.className = 'entry status-' + (entry.status || 'todo');
            p.textContent = entry.text;
            section.appendChild(p);
        });

        board.appendChild(section);
    });
}

// Expose for Phase 2
window.debouncedSave = debouncedSave;

document.addEventListener('DOMContentLoaded', loadBoard);
