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
