"""Unit tests for Stage 1 shell core."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from vfs_emulator import CommandParser, ShellCore

def test_parse_simple():
    cmd, args = CommandParser.parse("ls -l /tmp")
    assert cmd == "ls"
    assert args == ["-l", "/tmp"]

def test_parse_quoted():
    cmd, args = CommandParser.parse('cd "my folder"')
    assert cmd == "cd"
    assert args == ["my folder"]

def test_parse_unbalanced_quote():
    try:
        CommandParser.parse('ls "unclosed')
        assert False, "expected ValueError"
    except ValueError:
        pass

def test_ls_stub():
    core = ShellCore()
    out = core.execute("ls -a 'my dir'")
    assert "ls" in out
    assert "my dir" in out

def test_cd_stub():
    core = ShellCore()
    out = core.execute("cd /home")
    assert "cd" in out
    assert "/home" in out

def test_cd_too_many_args():
    core = ShellCore()
    out = core.execute("cd a b")
    assert "too many" in out.lower()

def test_unknown_command():
    core = ShellCore()
    out = core.execute("foobar")
    assert "unknown command" in out.lower()

def test_exit():
    core = ShellCore()
    out = core.execute("exit")
    assert out == "Bye."
    assert core.running is False

def test_empty_line():
    core = ShellCore()
    assert core.execute("   ") == ""