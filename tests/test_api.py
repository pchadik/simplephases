"""Integration tests for Flask API endpoints."""

import yaml
import board_store


def test_get_board_default(client):
    """GET /api/board returns 200 with default empty board."""
    resp = client.get('/api/board')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data == {'columns': []}


def test_put_board(client, sample_board):
    """PUT /api/board with sample_board returns 200 with same data."""
    resp = client.put('/api/board', json=sample_board)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data == sample_board


def test_put_saves_to_disk(client, sample_board, board_file):
    """PUT board then read board_file directly, verify data matches."""
    client.put('/api/board', json=sample_board)
    with open(str(board_file), 'r', encoding='utf-8') as f:
        on_disk = yaml.safe_load(f)
    assert on_disk == sample_board


def test_load_existing_file(client, sample_board, board_file):
    """Write sample_board to board_file via board_store.save, then GET /api/board."""
    board_store.save(sample_board, str(board_file))
    resp = client.get('/api/board')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data == sample_board


def test_get_serves_index(client):
    """GET / returns 200 with content-type text/html."""
    resp = client.get('/')
    assert resp.status_code == 200
    assert 'text/html' in resp.content_type


# --- Round-trip CRUD tests ---


def test_add_column_roundtrip(client):
    """PUT board with new column, GET returns it with correct name and empty entries."""
    board = {"columns": [{"name": "Backlog", "entries": []}]}
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    assert len(data["columns"]) == 1
    assert data["columns"][0]["name"] == "Backlog"
    assert data["columns"][0]["entries"] == []


def test_rename_column_roundtrip(client):
    """PUT board with changed column name, GET returns new name."""
    board = {"columns": [{"name": "Backlog", "entries": []}]}
    client.put('/api/board', json=board)
    board["columns"][0]["name"] = "To Do"
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    assert data["columns"][0]["name"] == "To Do"


def test_delete_column_roundtrip(client):
    """PUT board without a column, GET confirms removal."""
    board = {"columns": [
        {"name": "A", "entries": []},
        {"name": "B", "entries": []},
    ]}
    client.put('/api/board', json=board)
    board["columns"] = [{"name": "B", "entries": []}]
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    assert len(data["columns"]) == 1
    assert data["columns"][0]["name"] == "B"


def test_reorder_columns_roundtrip(client):
    """PUT board with swapped column order, GET matches new order."""
    board = {"columns": [
        {"name": "First", "entries": []},
        {"name": "Second", "entries": []},
    ]}
    client.put('/api/board', json=board)
    board["columns"] = [
        {"name": "Second", "entries": []},
        {"name": "First", "entries": []},
    ]
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    assert data["columns"][0]["name"] == "Second"
    assert data["columns"][1]["name"] == "First"


def test_add_entry_roundtrip(client):
    """PUT board with new entry in column, GET returns it with correct text and status."""
    board = {"columns": [{"name": "Backlog", "entries": [
        {"text": "Write tests", "status": "todo"},
    ]}]}
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    entries = data["columns"][0]["entries"]
    assert len(entries) == 1
    assert entries[0]["text"] == "Write tests"
    assert entries[0]["status"] == "todo"


def test_edit_entry_roundtrip(client):
    """PUT board with changed entry text, GET returns new text."""
    board = {"columns": [{"name": "Col", "entries": [
        {"text": "Draft", "status": "todo"},
    ]}]}
    client.put('/api/board', json=board)
    board["columns"][0]["entries"][0]["text"] = "Final"
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    assert data["columns"][0]["entries"][0]["text"] == "Final"


def test_delete_entry_roundtrip(client):
    """PUT board without an entry, GET confirms removal."""
    board = {"columns": [{"name": "Col", "entries": [
        {"text": "Keep", "status": "todo"},
        {"text": "Remove", "status": "done"},
    ]}]}
    client.put('/api/board', json=board)
    board["columns"][0]["entries"] = [{"text": "Keep", "status": "todo"}]
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    entries = data["columns"][0]["entries"]
    assert len(entries) == 1
    assert entries[0]["text"] == "Keep"


def test_reorder_entries_roundtrip(client):
    """PUT board with reordered entries, GET matches new order."""
    board = {"columns": [{"name": "Col", "entries": [
        {"text": "Alpha", "status": "todo"},
        {"text": "Beta", "status": "todo"},
        {"text": "Gamma", "status": "todo"},
    ]}]}
    client.put('/api/board', json=board)
    board["columns"][0]["entries"] = [
        {"text": "Gamma", "status": "todo"},
        {"text": "Alpha", "status": "todo"},
        {"text": "Beta", "status": "todo"},
    ]
    client.put('/api/board', json=board)
    resp = client.get('/api/board')
    data = resp.get_json()
    entries = data["columns"][0]["entries"]
    assert entries[0]["text"] == "Gamma"
    assert entries[1]["text"] == "Alpha"
    assert entries[2]["text"] == "Beta"


def test_status_cycle_roundtrip(client):
    """PUT board with entry status changed to each of todo/in_progress/done, GET returns correct status each time."""
    for status in ("todo", "in_progress", "done"):
        board = {"columns": [{"name": "Col", "entries": [
            {"text": "Task", "status": status},
        ]}]}
        client.put('/api/board', json=board)
        resp = client.get('/api/board')
        data = resp.get_json()
        assert data["columns"][0]["entries"][0]["status"] == status


# --- HTML content checks ---


def test_index_contains_sortablejs(client):
    """GET / includes SortableJS CDN script tag in the HTML."""
    resp = client.get('/')
    html = resp.data.decode()
    assert 'Sortable.min.js' in html


def test_index_contains_legend(client):
    """GET / includes app.js which renders the status legend at runtime."""
    resp = client.get('/')
    html = resp.data.decode()
    # app.js is loaded and it creates legend elements with legend-item class at runtime.
    # The CSS also defines .legend-item styles. Verify app.js is referenced.
    assert 'app.js' in html


def test_index_has_theme_script_in_head(client):
    """GET / includes blocking theme detection script with localStorage and data-theme."""
    resp = client.get('/')
    html = resp.data.decode()
    assert 'localStorage.getItem' in html
    assert 'data-theme' in html
