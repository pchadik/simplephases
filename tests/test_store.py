"""Tests for board_store.py -- YAML persistence layer."""

from board_store import load, save


def test_load_missing_file(board_file):
    """Load from nonexistent path returns default empty board."""
    result = load(str(board_file))
    assert result == {"columns": []}


def test_load_empty_file(board_file):
    """Load from empty file returns default empty board."""
    board_file.write_text("")
    result = load(str(board_file))
    assert result == {"columns": []}


def test_save_and_load_roundtrip(board_file, sample_board):
    """Save then load produces identical data."""
    save(sample_board, str(board_file))
    loaded = load(str(board_file))
    assert loaded == sample_board


def test_roundtrip_pathological_strings(board_file):
    """Pathological YAML strings survive round-trip as str."""
    pathological = ["yes", "no", "null", "true", "false", "on", "off", "2026-03-03"]
    board = {
        "columns": [
            {
                "name": "Test",
                "entries": [
                    {"text": val, "status": "todo"} for val in pathological
                ],
            }
        ]
    }
    save(board, str(board_file))
    loaded = load(str(board_file))
    for i, val in enumerate(pathological):
        entry_text = loaded["columns"][0]["entries"][i]["text"]
        assert isinstance(entry_text, str), f"Expected str, got {type(entry_text)} for {val!r}"
        assert entry_text == val, f"Expected {val!r}, got {entry_text!r}"


def test_coerce_hand_edited(board_file):
    """Hand-edited YAML with unquoted booleans/null is coerced to str on load."""
    # Write raw YAML bypassing safe_dump -- unquoted yes and null
    raw_yaml = (
        "columns:\n"
        "- name: Test\n"
        "  entries:\n"
        "  - text: yes\n"
        "    status: todo\n"
        "  - text: null\n"
        "    status: todo\n"
    )
    board_file.write_text(raw_yaml)
    loaded = load(str(board_file))
    # After coercion: yes -> "True" (lossy), null -> "None" (lossy)
    entry0 = loaded["columns"][0]["entries"][0]["text"]
    entry1 = loaded["columns"][0]["entries"][1]["text"]
    assert isinstance(entry0, str), f"Expected str, got {type(entry0)}"
    assert isinstance(entry1, str), f"Expected str, got {type(entry1)}"
    assert entry0 == "True"
    assert entry1 == "None"


def test_yaml_format(board_file, sample_board):
    """YAML output is block-style, no flow-style markers."""
    save(sample_board, str(board_file))
    content = board_file.read_text()
    assert content.startswith("columns:")
    assert "{" not in content, "Found flow-style dict marker"
    assert "[" not in content, "Found flow-style list marker"


def test_key_order(board_file, sample_board):
    """YAML preserves logical key order: name before entries."""
    save(sample_board, str(board_file))
    content = board_file.read_text()
    name_pos = content.index("name:")
    entries_pos = content.index("entries:")
    assert name_pos < entries_pos, "name should appear before entries"


def test_atomic_write(board_file, sample_board):
    """Atomic write: file exists at expected path, no temp files remain."""
    save(sample_board, str(board_file))
    assert board_file.exists(), "Board file should exist"
    # Check no .yaml.tmp files remain in directory
    tmp_files = list(board_file.parent.glob("*.yaml.tmp"))
    assert len(tmp_files) == 0, f"Temp files remain: {tmp_files}"


def test_save_creates_file(board_file, sample_board):
    """Save to nonexistent path creates the file."""
    assert not board_file.exists()
    save(sample_board, str(board_file))
    assert board_file.exists()


def test_all_statuses_roundtrip(board_file):
    """Board with entries in all 3 statuses round-trips through save+load correctly."""
    board = {"columns": [
        {"name": "Status Test", "entries": [
            {"text": "item a", "status": "todo"},
            {"text": "item b", "status": "in_progress"},
            {"text": "item c", "status": "done"},
        ]},
    ]}
    save(board, str(board_file))
    loaded = load(str(board_file))
    entries = loaded["columns"][0]["entries"]
    assert entries[0]["status"] == "todo"
    assert entries[1]["status"] == "in_progress"
    assert entries[2]["status"] == "done"
    assert entries[0]["text"] == "item a"
    assert entries[1]["text"] == "item b"
    assert entries[2]["text"] == "item c"
