/* SimplePhases - Interactive board with CRUD, SortableJS, status cycling, and theming
 *
 * Canonical board state lives in boardState. All rendering reads from it.
 * Mutation pattern: mutate boardState -> render() -> debouncedSave()
 * Exception: contenteditable blur and SortableJS onUpdate only call debouncedSave() (no render).
 */

var boardState = { columns: [] };
var saveTimeout = null;
var sortableInstances = [];

var STATUS_CYCLE = ['todo', 'in_progress', 'done'];
var STATUS_LABELS = { todo: 'To Do', in_progress: 'In Progress', done: 'Done' };

var THEME_OPTIONS = ['light', 'dark', 'system'];

/* === Helper Functions (Static Mode) === */

function escapeHtml(str) {
    var div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function coerceStrings(data) {
    if (!data || typeof data !== 'object' || !Array.isArray(data.columns)) return data;
    data.columns.forEach(function(col) {
        if (col.name != null && typeof col.name !== 'string') col.name = String(col.name);
        (col.entries || []).forEach(function(entry) {
            if (entry.text != null && typeof entry.text !== 'string') entry.text = String(entry.text);
            if (entry.status != null && typeof entry.status !== 'string') entry.status = String(entry.status);
        });
    });
    return data;
}

function triggerDownload(content, filename, mimeType) {
    var blob = new Blob([content], { type: mimeType });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

/* === Data Layer === */

async function loadBoard() {
    if (window.STATIC_MODE) {
        boardState = { columns: [] };
        render();
        return;
    }
    var resp = await fetch('/api/board');
    boardState = await resp.json();
    render();
}

async function saveBoard() {
    if (window.STATIC_MODE) return;
    await fetch('/api/board', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(boardState),
    });
}

function debouncedSave() {
    if (window.STATIC_MODE) return;
    if (saveTimeout) {
        clearTimeout(saveTimeout);
    }
    saveTimeout = setTimeout(saveBoard, 500);
}

/* === Theme Functions === */

function getThemeSetting() {
    return localStorage.getItem('theme') || 'system';
}

function resolveTheme(setting) {
    if (setting === 'system') {
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    return setting;
}

function applyTheme(setting) {
    var resolved = resolveTheme(setting);
    document.documentElement.setAttribute('data-theme', resolved);
    document.documentElement.setAttribute('data-theme-setting', setting);
    localStorage.setItem('theme', setting);
}

window.matchMedia('(prefers-color-scheme: dark)')
    .addEventListener('change', function() {
        if (getThemeSetting() === 'system') {
            applyTheme('system');
        }
    });

/* === Column Mutation Functions === */

function addColumn() {
    boardState.columns.push({ name: 'New Column', entries: [] });
    render();
    debouncedSave();
    // Focus the new column header for immediate renaming
    var headers = document.querySelectorAll('.column h3[contenteditable]');
    if (headers.length > 0) {
        var lastHeader = headers[headers.length - 1];
        lastHeader.focus();
        // Select all text for easy replacement
        var range = document.createRange();
        range.selectNodeContents(lastHeader);
        var sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
    }
}

function deleteColumn(colIndex) {
    if (!confirm('Delete this column and all its entries?')) return;
    boardState.columns.splice(colIndex, 1);
    render();
    debouncedSave();
}

function moveColumn(colIndex, direction) {
    var newIndex = colIndex + direction;
    if (newIndex < 0 || newIndex >= boardState.columns.length) return;
    var cols = boardState.columns;
    var temp = cols[colIndex];
    cols[colIndex] = cols[newIndex];
    cols[newIndex] = temp;
    render();
    debouncedSave();
}

/* === Entry Mutation Functions === */

function addEntry(colIndex) {
    boardState.columns[colIndex].entries.push({ text: '', status: 'todo' });
    render();
    debouncedSave();
    // Focus the new entry's contenteditable text element
    var column = document.querySelector('[data-col-index="' + colIndex + '"]');
    if (column) {
        var entryTexts = column.querySelectorAll('.entry-text[contenteditable]');
        if (entryTexts.length > 0) {
            entryTexts[entryTexts.length - 1].focus();
        }
    }
}

function deleteEntry(colIndex, entryIndex) {
    boardState.columns[colIndex].entries.splice(entryIndex, 1);
    render();
    debouncedSave();
}

function cycleStatus(colIndex, entryIndex) {
    var entry = boardState.columns[colIndex].entries[entryIndex];
    var currentIdx = STATUS_CYCLE.indexOf(entry.status);
    var nextIdx = (currentIdx + 1) % STATUS_CYCLE.length;
    entry.status = STATUS_CYCLE[nextIdx];
    render();
    debouncedSave();
}

/* === Data Portability Functions === */

function downloadYaml() {
    if (window.STATIC_MODE) {
        var yamlStr = jsyaml.dump(boardState, { noRefs: true, sortKeys: false });
        triggerDownload(yamlStr, 'board.yaml', 'application/x-yaml');
        return;
    }
    saveBoard().then(function() {
        window.location.href = '/api/board/download-yaml';
    });
}

function downloadHtml() {
    if (window.STATIC_MODE) {
        fetch('style.css')
            .then(function(resp) { return resp.text(); })
            .then(function(css) {
                var html = buildSnapshotHtml(css, boardState);
                triggerDownload(html, 'board-snapshot.html', 'text/html');
            });
        return;
    }
    saveBoard().then(function() {
        window.location.href = '/api/board/download-html';
    });
}

function buildSnapshotHtml(css, board) {
    var cols = board.columns || [];
    var colsHtml = '';
    if (cols.length > 0) {
        colsHtml = '<div class="columns-container">';
        cols.forEach(function(col) {
            colsHtml += '<section class="column"><div class="column-header"><h3>' +
                escapeHtml(col.name) + '</h3></div><div class="entries">';
            (col.entries || []).forEach(function(entry) {
                colsHtml += '<div class="entry status-' + (entry.status || 'todo') + '">' +
                    '<span class="entry-text">' + escapeHtml(entry.text) + '</span></div>';
            });
            colsHtml += '</div></section>';
        });
        colsHtml += '</div>';
    } else {
        colsHtml = '<p class="empty-message">No columns.</p>';
    }

    return '<!DOCTYPE html>\n<html lang="en" data-theme="light">\n<head>\n' +
        '<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n' +
        '<title>SimplePhases Board Snapshot</title>\n<style>\n' + css + '\n</style>\n</head>\n<body>\n' +
        '<div id="board">\n  <div class="toolbar">\n    <span style="font-weight:600;">SimplePhases Board Snapshot</span>\n' +
        '    <div class="legend">\n' +
        '      <span class="legend-item"><span class="legend-color status-todo"></span><span>To Do</span></span>\n' +
        '      <span class="legend-item"><span class="legend-color status-in_progress"></span><span>In Progress</span></span>\n' +
        '      <span class="legend-item"><span class="legend-color status-done"></span><span>Done</span></span>\n' +
        '    </div>\n  </div>\n' + colsHtml + '\n</div>\n</body>\n</html>';
}

function uploadYaml() {
    var input = document.createElement('input');
    input.type = 'file';
    input.accept = '.yaml,.yml';
    input.addEventListener('change', function() {
        if (!input.files || input.files.length === 0) return;
        if (!confirm('This will replace your current board. Continue?')) return;

        if (window.STATIC_MODE) {
            var reader = new FileReader();
            reader.onload = function(e) {
                try {
                    var data = jsyaml.load(e.target.result);
                } catch (err) {
                    alert('Upload failed: Invalid YAML file');
                    return;
                }
                if (!data || typeof data !== 'object' || !Array.isArray(data.columns)) {
                    alert('Upload failed: Invalid board format');
                    return;
                }
                coerceStrings(data);
                boardState = data;
                render();
            };
            reader.readAsText(input.files[0]);
            return;
        }

        var formData = new FormData();
        formData.append('file', input.files[0]);
        fetch('/api/board/upload', { method: 'POST', body: formData })
            .then(function(resp) {
                if (!resp.ok) {
                    return resp.json().then(function(errData) {
                        throw new Error(errData.error || 'Upload failed');
                    });
                }
                return resp.json();
            })
            .then(function(data) {
                boardState = data;
                render();
            })
            .catch(function(err) {
                alert('Upload failed: ' + err.message);
            });
    });
    input.click();
}

function newProject() {
    if (!confirm('Start a new blank project? All current data will be cleared.')) return;
    boardState = { columns: [] };
    render();
    saveBoard();
}

/* === Contenteditable Setup Helper === */

function setupContentEditable(element, commitFn, originalText) {
    element.addEventListener('blur', function() {
        var newText = element.textContent.trim();
        if (newText === '') {
            element.textContent = originalText;
        } else {
            commitFn(newText);
        }
    });

    element.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            element.blur();
        } else if (e.key === 'Escape') {
            element.textContent = originalText;
            element.blur();
        }
    });
}

/* === Toolbar Rendering === */

function renderToolbar(container) {
    var toolbar = document.createElement('div');
    toolbar.className = 'toolbar';

    // Left side: Add Column button
    var addBtn = document.createElement('button');
    addBtn.className = 'btn-add';
    addBtn.textContent = '+ Add Column';
    addBtn.addEventListener('click', function() {
        addColumn();
    });
    toolbar.appendChild(addBtn);

    // File actions group
    var fileActions = document.createElement('div');
    fileActions.className = 'file-actions';

    var dlYamlBtn = document.createElement('button');
    dlYamlBtn.className = 'btn-add';
    dlYamlBtn.textContent = 'Download YAML';
    dlYamlBtn.addEventListener('click', downloadYaml);
    fileActions.appendChild(dlYamlBtn);

    var dlHtmlBtn = document.createElement('button');
    dlHtmlBtn.className = 'btn-add';
    dlHtmlBtn.textContent = 'Download HTML';
    dlHtmlBtn.addEventListener('click', downloadHtml);
    fileActions.appendChild(dlHtmlBtn);

    var ulYamlBtn = document.createElement('button');
    ulYamlBtn.className = 'btn-add';
    ulYamlBtn.textContent = 'Upload YAML';
    ulYamlBtn.addEventListener('click', uploadYaml);
    fileActions.appendChild(ulYamlBtn);

    var newProjBtn = document.createElement('button');
    newProjBtn.className = 'btn-add';
    newProjBtn.textContent = 'New Project';
    newProjBtn.addEventListener('click', newProject);
    fileActions.appendChild(newProjBtn);

    toolbar.appendChild(fileActions);

    // Center: Legend
    var legend = document.createElement('div');
    legend.className = 'legend';
    STATUS_CYCLE.forEach(function(status) {
        var item = document.createElement('span');
        item.className = 'legend-item';

        var colorBox = document.createElement('span');
        colorBox.className = 'legend-color status-' + status;

        var label = document.createElement('span');
        label.textContent = STATUS_LABELS[status];

        item.appendChild(colorBox);
        item.appendChild(label);
        legend.appendChild(item);
    });
    toolbar.appendChild(legend);

    // Right side: Theme select
    var select = document.createElement('select');
    select.className = 'theme-select';
    THEME_OPTIONS.forEach(function(opt) {
        var option = document.createElement('option');
        option.value = opt;
        option.textContent = opt.charAt(0).toUpperCase() + opt.slice(1);
        select.appendChild(option);
    });
    select.value = getThemeSetting();
    select.addEventListener('change', function() {
        applyTheme(select.value);
    });
    toolbar.appendChild(select);

    container.appendChild(toolbar);
}

/* === Column Rendering === */

function createColumnElement(col, colIndex) {
    var section = document.createElement('section');
    section.className = 'column';
    section.setAttribute('data-col-index', colIndex);

    // Column header
    var header = document.createElement('div');
    header.className = 'column-header';

    var heading = document.createElement('h3');
    heading.setAttribute('contenteditable', 'true');
    heading.textContent = col.name;
    setupContentEditable(heading, function(newText) {
        boardState.columns[colIndex].name = newText;
        debouncedSave();
    }, col.name);
    header.appendChild(heading);

    // Left arrow button
    var leftBtn = document.createElement('button');
    leftBtn.className = 'btn-icon';
    leftBtn.textContent = '\u2190';
    leftBtn.title = 'Move left';
    if (colIndex === 0) {
        leftBtn.disabled = true;
    }
    leftBtn.addEventListener('click', function() {
        moveColumn(colIndex, -1);
    });
    header.appendChild(leftBtn);

    // Right arrow button
    var rightBtn = document.createElement('button');
    rightBtn.className = 'btn-icon';
    rightBtn.textContent = '\u2192';
    rightBtn.title = 'Move right';
    if (colIndex === boardState.columns.length - 1) {
        rightBtn.disabled = true;
    }
    rightBtn.addEventListener('click', function() {
        moveColumn(colIndex, +1);
    });
    header.appendChild(rightBtn);

    // Delete button
    var delBtn = document.createElement('button');
    delBtn.className = 'btn-icon';
    delBtn.textContent = '\u00d7';
    delBtn.title = 'Delete column';
    delBtn.addEventListener('click', function() {
        deleteColumn(colIndex);
    });
    header.appendChild(delBtn);

    section.appendChild(header);

    // Entries container
    var entriesDiv = document.createElement('div');
    entriesDiv.className = 'entries';

    (col.entries || []).forEach(function(entry, entryIndex) {
        var entryEl = document.createElement('div');
        entryEl.className = 'entry status-' + (entry.status || 'todo');
        entryEl.setAttribute('data-entry-index', entryIndex);

        // Drag handle
        var handle = document.createElement('span');
        handle.className = 'drag-handle';
        handle.textContent = '\u2630';
        entryEl.appendChild(handle);

        // Entry text (contenteditable)
        var textSpan = document.createElement('span');
        textSpan.className = 'entry-text';
        textSpan.setAttribute('contenteditable', 'true');
        textSpan.textContent = entry.text;
        setupContentEditable(textSpan, function(newText) {
            boardState.columns[colIndex].entries[entryIndex].text = newText;
            debouncedSave();
        }, entry.text);
        entryEl.appendChild(textSpan);

        // Status cycling button
        var statusBtn = document.createElement('button');
        statusBtn.className = 'btn-icon';
        statusBtn.textContent = '\u25cf';
        statusBtn.title = 'Cycle status: ' + STATUS_LABELS[entry.status || 'todo'];
        statusBtn.addEventListener('click', function() {
            cycleStatus(colIndex, entryIndex);
        });
        entryEl.appendChild(statusBtn);

        // Delete entry button
        var entryDelBtn = document.createElement('button');
        entryDelBtn.className = 'btn-icon';
        entryDelBtn.textContent = '\u00d7';
        entryDelBtn.title = 'Delete entry';
        entryDelBtn.addEventListener('click', function() {
            deleteEntry(colIndex, entryIndex);
        });
        entryEl.appendChild(entryDelBtn);

        entriesDiv.appendChild(entryEl);
    });

    section.appendChild(entriesDiv);

    // Add entry button
    var addEntryBtn = document.createElement('button');
    addEntryBtn.className = 'btn-add';
    addEntryBtn.textContent = '+ Add Entry';
    addEntryBtn.addEventListener('click', function() {
        addEntry(colIndex);
    });
    section.appendChild(addEntryBtn);

    return section;
}

/* === Main Render === */

function render() {
    // 1. Destroy old SortableJS instances
    sortableInstances.forEach(function(s) { s.destroy(); });
    sortableInstances = [];

    // 2. Clear board
    var board = document.getElementById('board');
    board.innerHTML = '';

    // 3. Render toolbar
    renderToolbar(board);

    // 3b. Static mode banner
    if (window.STATIC_MODE) {
        var banner = document.createElement('div');
        banner.className = 'static-mode-banner';
        banner.textContent = 'In-Memory Only \u2014 Changes are not saved. Use "Download YAML" to export your board.';
        board.appendChild(banner);
    }

    // 4. Empty state
    if (!boardState.columns || boardState.columns.length === 0) {
        var msg = document.createElement('p');
        msg.className = 'empty-message';
        msg.textContent = "No columns yet. Click '+' to add one.";
        board.appendChild(msg);
        return;
    }

    // 5. Create columns container
    var columnsContainer = document.createElement('div');
    columnsContainer.className = 'columns-container';

    boardState.columns.forEach(function(col, colIndex) {
        columnsContainer.appendChild(createColumnElement(col, colIndex));
    });

    // 6. Append to board
    board.appendChild(columnsContainer);

    // 7. Initialize SortableJS on each column's .entries container
    boardState.columns.forEach(function(col, colIndex) {
        var container = columnsContainer.querySelector('[data-col-index="' + colIndex + '"] .entries');
        if (container) {
            sortableInstances.push(Sortable.create(container, {
                animation: 150,
                ghostClass: 'sortable-ghost',
                handle: '.drag-handle',
                onUpdate: function(evt) {
                    var entries = boardState.columns[colIndex].entries;
                    var moved = entries.splice(evt.oldIndex, 1)[0];
                    entries.splice(evt.newIndex, 0, moved);
                    debouncedSave();
                    // Do NOT call render() -- SortableJS already moved the DOM
                }
            }));
        }
    });

    // 8. Update theme select value
    var themeSelect = board.querySelector('.theme-select');
    if (themeSelect) {
        themeSelect.value = getThemeSetting();
    }
}

/* === Init === */

document.addEventListener('DOMContentLoaded', loadBoard);
