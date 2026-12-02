"""Regression coverage for imported test functions during discovery."""

import sys
from unittest.mock import patch

from pygrit.all_tests import discover
from pygrit.scripts.runner import main


def test_discover_does_not_collect_imported_test_functions(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "test_original.py").write_text(
        "def test_original():\n    pass\n", encoding="utf-8"
    )
    (tmp_path / "test_reexport.py").write_text(
        "from test_original import test_original\n"
        "def test_local():\n    pass\n", encoding="utf-8"
    )

    with patch.dict(sys.modules):
        cases = discover(tmp_path)

    assert [case.__name__ for case in cases] == ["test_original", "test_local"]


def test_runner_reports_imported_failure_only_once(tmp_path, capsys, monkeypatch):
    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "test_failure_source.py").write_text(
        "def test_original():\n    raise AssertionError('original failure')\n",
        encoding="utf-8",
    )
    (tmp_path / "test_reexport.py").write_text(
        "from test_failure_source import test_original\n"
        "def test_local():\n    pass\n", encoding="utf-8"
    )

    with patch.dict(sys.modules):
        assert main([str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "1 passed, 1 failed (exit 1)" in output
    assert output.count("FAILED test_original: original failure") == 1
