"""Flask application for SimplePhases board.

Serves the SPA shell and exposes GET/PUT /api/board endpoints
wired to the board_store persistence layer.  Includes data
portability endpoints for YAML download, HTML snapshot, and
YAML upload with validation.
"""

import os
from io import BytesIO

import yaml
from flask import Flask, request, jsonify, send_file, render_template_string

import board_store as store

app = Flask(__name__, static_folder='static', static_url_path='')


# ---------------------------------------------------------------------------
# HTML snapshot template (module-level constant)
# ---------------------------------------------------------------------------
SNAPSHOT_TEMPLATE = '''<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SimplePhases Board Snapshot</title>
<style>
{{ css }}
</style>
</head>
<body>
<div id="board">
  <div class="toolbar">
    <span style="font-weight:600;">SimplePhases Board Snapshot</span>
    <div class="legend">
      <span class="legend-item"><span class="legend-color status-todo"></span><span>To Do</span></span>
      <span class="legend-item"><span class="legend-color status-in_progress"></span><span>In Progress</span></span>
      <span class="legend-item"><span class="legend-color status-done"></span><span>Done</span></span>
    </div>
  </div>
  {% if columns %}
  <div class="columns-container">
    {% for col in columns %}
    <section class="column">
      <div class="column-header"><h3>{{ col.name }}</h3></div>
      <div class="entries">
        {% for entry in col.entries %}
        <div class="entry status-{{ entry.status or 'todo' }}">
          <span class="entry-text">{{ entry.text }}</span>
        </div>
        {% endfor %}
      </div>
    </section>
    {% endfor %}
  </div>
  {% else %}
  <p class="empty-message">No columns.</p>
  {% endif %}
</div>
</body>
</html>'''


@app.route('/')
def index():
    return app.send_static_file('index.html')


@app.route('/api/board', methods=['GET'])
def get_board():
    board = store.load()
    return jsonify(board)


@app.route('/api/board', methods=['PUT'])
def put_board():
    board = request.get_json()
    store.save(board)
    return jsonify(board)


# ---------------------------------------------------------------------------
# Data Portability Endpoints
# ---------------------------------------------------------------------------


@app.route('/api/board/download-yaml')
def download_yaml():
    """Return the current board as a downloadable YAML file."""
    board = store.load()
    yaml_bytes = yaml.safe_dump(
        board, default_flow_style=False, sort_keys=False, allow_unicode=True
    ).encode('utf-8')
    buf = BytesIO(yaml_bytes)
    buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name='board.yaml',
        mimetype='application/x-yaml',
    )


@app.route('/api/board/download-html')
def download_html():
    """Return the current board as a self-contained HTML snapshot."""
    board = store.load()
    css_path = os.path.join(app.static_folder, 'style.css')
    with open(css_path, 'r', encoding='utf-8') as f:
        css = f.read()
    html = render_template_string(
        SNAPSHOT_TEMPLATE,
        css=css,
        columns=board.get('columns', []),
    )
    buf = BytesIO(html.encode('utf-8'))
    buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name='board-snapshot.html',
        mimetype='text/html',
    )


@app.route('/api/board/upload', methods=['POST'])
def upload_board():
    """Accept an uploaded YAML file, validate it, and replace the board state."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    f = request.files['file']
    if f.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    try:
        content = f.read().decode('utf-8')
        data = yaml.safe_load(content)
    except (UnicodeDecodeError, yaml.YAMLError):
        return jsonify({'error': 'Invalid YAML file'}), 400
    if not isinstance(data, dict) or 'columns' not in data:
        return jsonify({'error': 'Invalid board format: missing "columns" key'}), 400
    if not isinstance(data['columns'], list):
        return jsonify({'error': 'Invalid board format: "columns" must be a list'}), 400
    data = store._coerce_strings(data)
    store.save(data)
    return jsonify(data)


if __name__ == '__main__':
    import webbrowser
    import os
    from threading import Timer
    port = 5160
    if not os.environ.get('WERKZEUG_RUN_MAIN'):
        Timer(1.0, lambda: webbrowser.open(f'http://127.0.0.1:{port}/')).start()
    app.run(host='0.0.0.0', port=port, debug=True)
