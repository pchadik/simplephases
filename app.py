"""Flask application for SimplePhases board.

Serves the SPA shell and exposes GET/PUT /api/board endpoints
wired to the board_store persistence layer.
"""

from flask import Flask, request, jsonify
import board_store as store

app = Flask(__name__, static_folder='static', static_url_path='')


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


if __name__ == '__main__':
    import webbrowser
    import os
    from threading import Timer
    port = 5160
    if not os.environ.get('WERKZEUG_RUN_MAIN'):
        Timer(1.0, lambda: webbrowser.open(f'http://127.0.0.1:{port}/')).start()
    app.run(host='0.0.0.0', port=port, debug=True)
