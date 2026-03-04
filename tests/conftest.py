import pytest


@pytest.fixture
def board_file(tmp_path):
    """Return a path to a temp board.yaml file (does not create it)."""
    return tmp_path / "board.yaml"


@pytest.fixture
def client(board_file, monkeypatch):
    """Flask test client with board_store.BOARD_FILE patched to tmp_path."""
    import board_store
    monkeypatch.setattr(board_store, 'BOARD_FILE', str(board_file))
    from app import app
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c


@pytest.fixture
def sample_board():
    """Return a dict representing a board with 2 columns, 3 entries total,
    including pathological strings as entry text values."""
    return {
        "columns": [
            {
                "name": "Backlog",
                "entries": [
                    {"text": "yes", "status": "todo"},
                    {"text": "null", "status": "in_progress"},
                ],
            },
            {
                "name": "Sprint 1",
                "entries": [
                    {"text": "2026-03-03", "status": "done"},
                ],
            },
        ]
    }


@pytest.fixture
def board_yaml_content():
    """Return raw YAML string of the sample board (hand-written,
    matching the canonical schema from RESEARCH.md)."""
    return (
        "columns:\n"
        "- name: Backlog\n"
        "  entries:\n"
        "  - text: 'yes'\n"
        "    status: todo\n"
        "  - text: 'null'\n"
        "    status: in_progress\n"
        "- name: Sprint 1\n"
        "  entries:\n"
        "  - text: '2026-03-03'\n"
        "    status: done\n"
    )
