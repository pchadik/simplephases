"""YAML persistence layer for SimplePhases board data.

Provides atomic read/write of board state to a YAML file with
round-trip fidelity for pathological strings and post-load coercion
for hand-edited files.
"""

import os
import tempfile
import yaml

BOARD_FILE = 'board.yaml'
DEFAULT_BOARD = {'columns': []}


def load(filepath=None):
    """Load board from YAML file. Returns default board if file missing or empty."""
    if filepath is None:
        filepath = BOARD_FILE
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        if data is None:
            return dict(DEFAULT_BOARD)
        return _coerce_strings(data)
    except FileNotFoundError:
        return dict(DEFAULT_BOARD)


def save(data, filepath=None):
    """Atomically write board data to YAML file.

    Uses tempfile.mkstemp in the same directory as the target file
    followed by os.replace for atomic rename. Ensures no partial
    writes on crash.
    """
    if filepath is None:
        filepath = BOARD_FILE
    dumped = yaml.safe_dump(
        data,
        default_flow_style=False,
        sort_keys=False,
        allow_unicode=True,
    )
    dirpath = os.path.dirname(os.path.abspath(filepath))
    fd, tmp_path = tempfile.mkstemp(dir=dirpath, suffix='.yaml.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(dumped)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, filepath)
    except:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _coerce_strings(data):
    """Force known string fields to str after loading.

    Handles the case where a human edits the YAML and writes
    'yes' or 'null' without quotes, which safe_load interprets
    as bool/None.
    """
    if not isinstance(data, dict) or 'columns' not in data:
        return data
    for col in data.get('columns', []):
        if 'name' in col and not isinstance(col['name'], str):
            col['name'] = str(col['name'])
        for entry in col.get('entries', []):
            if 'text' in entry and not isinstance(entry['text'], str):
                entry['text'] = str(entry['text'])
            if 'status' in entry and not isinstance(entry['status'], str):
                entry['status'] = str(entry['status'])
    return data
