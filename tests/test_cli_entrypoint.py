"""The installed console command must run the same CLI as the module."""
import importlib.metadata
import subprocess


def test_installed_console_script_runs_tests(tmp_path):
    entrypoints = importlib.metadata.distribution("pygrit").entry_points
    command = next(ep for ep in entrypoints if ep.group == "console_scripts" and ep.name == "pygrit")
    assert command.value == "pygrit.scripts.runner:main"
    (tmp_path / "test_sample.py").write_text("def test_ok():\n    pass\n", encoding="utf-8")
    result = subprocess.run(["pygrit", str(tmp_path)], capture_output=True, text=True, timeout=10)
    assert result.returncode == 0
    assert "1 passed, 0 failed" in result.stdout
