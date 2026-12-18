"""Unit tests for Stage 2 configuration."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from vfs_emulator import (
    ShellCore,
    StartupRunner,
    parse_args,
    format_debug,
)

def test_parse_args_defaults():
    args = parse_args([])
    assert args.vfs_path == ""
    assert args.startup_script == ""
    assert args.debug is False

def test_parse_args_full():
    args = parse_args(
        ["--vfs-path", "/tmp/vfs", "--startup-script", "s.txt", "--debug"]
    )
    assert args.vfs_path == "/tmp/vfs"
    assert args.startup_script == "s.txt"
    assert args.debug is True

def test_format_debug():
    args = parse_args(["--vfs-path", "/tmp/vfs"])
    text = format_debug(args)
    assert "vfs_path = /tmp/vfs" in text
    assert "startup_script = (not set)" in text

def test_startup_runner_missing_file():
    core = ShellCore()
    runner = StartupRunner(core, "/no/such/file.txt")
    try:
        runner.run()
        assert False, "expected FileNotFoundError"
    except FileNotFoundError:
        pass

def test_startup_runner_skips_bad_lines():
    content = (
        "# comment\n"
        "ls\n"
        "unknown_cmd\n"
        "cd /tmp\n"
        "exit\n"
    )
    with tempfile.NamedTemporaryFile(
        "w", suffix=".txt", delete=False, encoding="utf-8"
    ) as fh:
        fh.write(content)
        path = fh.name
    try:
        core = ShellCore()
        runner = StartupRunner(core, path)
        transcript = runner.run()
        text = "\n".join(transcript)
        assert "$ ls" in text
        assert "ls: (no arguments)" in text
        assert "unknown command" in text
        assert "$ cd /tmp" in text
        assert "Bye." in text
        assert core.running is False
    finally:
        os.unlink(path)
