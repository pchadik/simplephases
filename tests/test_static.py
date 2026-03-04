"""Tests for STATIC_MODE code presence in app.js and docs/ file integrity.

These are file-content-based tests that read source files and verify
expected patterns exist. Tests 1-10 check STATIC_MODE branches in app.js
and banner CSS. Tests 11-15 check docs/ directory (expected to fail until
Plan 02 creates docs/).
"""

import pytest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _read(rel_path):
    """Read a project file and return its content as a string."""
    return (PROJECT_ROOT / rel_path).read_text(encoding='utf-8')


# ── Tests 1-10: STATIC_MODE code in app.js / style.css ──────────────


def test_app_js_has_static_mode_flag():
    content = _read('static/app.js')
    assert 'window.STATIC_MODE' in content


def test_app_js_static_load_board():
    content = _read('static/app.js')
    # loadBoard should have a STATIC_MODE branch that sets empty boardState
    assert 'window.STATIC_MODE' in content
    assert 'columns: []' in content or "columns: []" in content


def test_app_js_static_save_noop():
    content = _read('static/app.js')
    # saveBoard should have STATIC_MODE early return
    lines = content.split('\n')
    in_save = False
    found = False
    for line in lines:
        if 'function saveBoard' in line:
            in_save = True
        if in_save and 'STATIC_MODE' in line:
            found = True
            break
        if in_save and line.strip().startswith('function ') and 'saveBoard' not in line:
            break
    assert found, "saveBoard should have a STATIC_MODE branch"


def test_app_js_static_download_yaml():
    content = _read('static/app.js')
    # downloadYaml should have STATIC_MODE branch using jsyaml.dump
    assert 'jsyaml.dump' in content


def test_app_js_static_upload_yaml():
    content = _read('static/app.js')
    # uploadYaml should have STATIC_MODE branch using jsyaml.load
    assert 'jsyaml.load' in content


def test_app_js_static_download_html():
    content = _read('static/app.js')
    # downloadHtml should have STATIC_MODE branch using buildSnapshotHtml
    assert 'buildSnapshotHtml' in content


def test_app_js_static_banner():
    content = _read('static/app.js')
    # render function should create a static-mode-banner element
    assert 'static-mode-banner' in content


def test_app_js_has_escape_html():
    content = _read('static/app.js')
    assert 'function escapeHtml' in content


def test_app_js_has_coerce_strings():
    content = _read('static/app.js')
    assert 'function coerceStrings' in content


def test_style_css_has_banner():
    content = _read('static/style.css')
    assert '.static-mode-banner' in content


# ── Tests 11-15: docs/ directory (marked for Plan 02) ───────────────


@pytest.mark.docs
def test_docs_index_exists():
    assert (PROJECT_ROOT / 'docs' / 'index.html').is_file()


@pytest.mark.docs
def test_docs_index_has_static_mode():
    content = _read('docs/index.html')
    assert 'STATIC_MODE' in content
    assert 'true' in content.lower()


@pytest.mark.docs
def test_docs_index_has_js_yaml_cdn():
    content = _read('docs/index.html')
    assert 'js-yaml' in content


@pytest.mark.docs
def test_docs_app_js_matches():
    app_js = _read('static/app.js')
    docs_js = _read('docs/app.js')
    assert app_js == docs_js


@pytest.mark.docs
def test_docs_style_css_matches():
    style_css = _read('static/style.css')
    docs_css = _read('docs/style.css')
    assert style_css == docs_css
