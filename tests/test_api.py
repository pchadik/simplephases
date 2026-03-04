"""Integration tests for Flask API endpoints."""

import io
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


# --- Data Portability: YAML Download (DATA-01) ---


def test_download_yaml(client, sample_board):
    """GET /api/board/download-yaml returns 200 with YAML content matching board state."""
    client.put('/api/board', json=sample_board)
    resp = client.get('/api/board/download-yaml')
    assert resp.status_code == 200
    assert 'yaml' in resp.content_type
    assert 'board.yaml' in resp.headers.get('Content-Disposition', '')
    parsed = yaml.safe_load(resp.data)
    assert parsed == sample_board


def test_download_yaml_matches_state(client):
    """PUT a specific board, GET /api/board/download-yaml, verify YAML body matches PUT data."""
    board = {"columns": [{"name": "TestCol", "entries": [
        {"text": "Item1", "status": "todo"},
        {"text": "Item2", "status": "done"},
    ]}]}
    client.put('/api/board', json=board)
    resp = client.get('/api/board/download-yaml')
    parsed = yaml.safe_load(resp.data)
    assert parsed == board


# --- Data Portability: HTML Snapshot (DATA-02) ---


def test_download_html_self_contained(client, sample_board):
    """GET /api/board/download-html returns self-contained HTML with inlined CSS, no external refs."""
    client.put('/api/board', json=sample_board)
    resp = client.get('/api/board/download-html')
    assert resp.status_code == 200
    assert 'text/html' in resp.content_type
    body = resp.data.decode('utf-8')
    assert '<style>' in body
    assert 'href="/style.css"' not in body
    assert 'src=' not in body


def test_download_html_contains_data(client):
    """GET /api/board/download-html contains board column names and entry text."""
    board = {"columns": [{"name": "TestCol", "entries": [
        {"text": "TestEntry", "status": "todo"},
    ]}]}
    client.put('/api/board', json=board)
    resp = client.get('/api/board/download-html')
    body = resp.data.decode('utf-8')
    assert 'TestCol' in body
    assert 'TestEntry' in body


# --- Data Portability: Upload (DATA-03) ---


def test_upload_valid_yaml(client):
    """POST /api/board/upload with valid YAML replaces board state and persists."""
    board = {"columns": [{"name": "Uploaded", "entries": [
        {"text": "Task1", "status": "done"},
    ]}]}
    yaml_content = yaml.safe_dump(board, default_flow_style=False, sort_keys=False)
    data = {'file': (io.BytesIO(yaml_content.encode('utf-8')), 'board.yaml')}
    resp = client.post('/api/board/upload', data=data, content_type='multipart/form-data')
    assert resp.status_code == 200
    assert resp.get_json() == board
    # Verify persistence
    get_resp = client.get('/api/board')
    assert get_resp.get_json() == board


def test_upload_invalid_yaml(client):
    """POST /api/board/upload with invalid YAML returns 400 with error."""
    data = {'file': (io.BytesIO(b'{{{{not yaml'), 'bad.yaml')}
    resp = client.post('/api/board/upload', data=data, content_type='multipart/form-data')
    assert resp.status_code == 400
    assert 'error' in resp.get_json()


def test_upload_bad_schema(client):
    """POST /api/board/upload with valid YAML but no 'columns' key returns 400."""
    data = {'file': (io.BytesIO(b'name: foo'), 'schema.yaml')}
    resp = client.post('/api/board/upload', data=data, content_type='multipart/form-data')
    assert resp.status_code == 400
    assert 'columns' in resp.get_json()['error']


def test_upload_no_file(client):
    """POST /api/board/upload with no file field returns 400."""
    resp = client.post('/api/board/upload', data={}, content_type='multipart/form-data')
    assert resp.status_code == 400
    assert 'error' in resp.get_json()


def test_upload_coerces_strings(client):
    """POST /api/board/upload with unquoted booleans coerces them to strings."""
    # Unquoted yes/null in YAML become True/None via yaml.safe_load.
    # _coerce_strings converts them to str representations so they are
    # never Python bool/None in the JSON response.
    yaml_content = (
        "columns:\n"
        "- name: Col\n"
        "  entries:\n"
        "  - text: yes\n"
        "    status: todo\n"
        "  - text: null\n"
        "    status: done\n"
    )
    data = {'file': (io.BytesIO(yaml_content.encode('utf-8')), 'coerce.yaml')}
    resp = client.post('/api/board/upload', data=data, content_type='multipart/form-data')
    assert resp.status_code == 200
    result = resp.get_json()
    entries = result['columns'][0]['entries']
    # yaml.safe_load normalises yes->True, null->None; str() gives 'True'/'None'
    assert isinstance(entries[0]['text'], str)
    assert isinstance(entries[1]['text'], str)
    assert entries[0]['text'] == 'True'
    assert entries[1]['text'] == 'None'
