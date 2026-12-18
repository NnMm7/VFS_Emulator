"""VFS Emulator - Stage 2: Configuration.

Adds command-line parameters (VFS path, startup script path), startup
script execution with echo of input/output, and debug output of all
parameters at launch.
"""

import argparse
import os
import shlex
import sys
import tkinter as tk
from tkinter import scrolledtext
from typing import List, Optional, Tuple

WINDOW_TITLE = "VFS Emulator"
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 500
PROMPT = "$ "
FONT_FAMILY = "Courier New"
FONT_SIZE = 11

class CommandParser:
    """Parses input lines into command name and argument list."""

    @staticmethod
    def parse(line: str) -> Tuple[str, List[str]]:
        """Parse a command line into (command, args)."""
        try:
            tokens = shlex.split(line)
        except ValueError as exc:
            raise ValueError(f"Parse error: {exc}") from exc
        if not tokens:
            return "", []
        return tokens[0], tokens[1:]

class ShellCore:
    """Core shell logic independent of GUI."""

    def __init__(self) -> None:
        self.running = True

    def execute(self, line: str) -> str:
        """Execute a command line and return output text."""
        line = line.strip()
        if not line:
            return ""
        try:
            cmd, args = CommandParser.parse(line)
        except ValueError as exc:
            return f"Error: {exc}"
        if not cmd:
            return ""
        handler = self._dispatch(cmd)
        if handler is None:
            return f"Error: unknown command '{cmd}'"
        return handler(args)

    def _dispatch(self, cmd: str):
        """Return handler function for command name or None."""
        handlers = {
            "ls": self._cmd_ls,
            "cd": self._cmd_cd,
            "exit": self._cmd_exit,
        }
        return handlers.get(cmd)

    def _cmd_ls(self, args: List[str]) -> str:
        """Stub ls: prints command name and arguments."""
        if not args:
            return "ls: (no arguments)"
        joined = ", ".join(f"'{a}'" for a in args)
        return f"ls: arguments: {joined}"

    def _cmd_cd(self, args: List[str]) -> str:
        """Stub cd: prints command name and arguments."""
        if not args:
            return "cd: (no arguments)"
        if len(args) > 1:
            return "cd: error: too many arguments"
        return f"cd: target: '{args[0]}'"

    def _cmd_exit(self, args: List[str]) -> str:
        """Exit command: stops the shell."""
        self.running = False
        return "Bye."

class StartupRunner:
    """Executes a startup script, echoing input and output."""

    def __init__(self, core: ShellCore, script_path: str) -> None:
        self.core = core
        self.script_path = script_path
        self.transcript: List[str] = []

    def run(self) -> List[str]:
        """Read script lines, execute each, collect transcript."""
        if not os.path.isfile(self.script_path):
            raise FileNotFoundError(
                f"Startup script not found: {self.script_path}"
            )
        with open(self.script_path, "r", encoding="utf-8") as fh:
            for raw in fh:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                self.transcript.append(PROMPT + line)
                try:
                    out = self.core.execute(line)
                except Exception as exc:  # noqa: BLE001
                    out = f"Error: {exc}"
                if out:
                    self.transcript.append(out)
                if not self.core.running:
                    break
        return self.transcript

class VfsGui:
    """Tkinter GUI for the VFS emulator."""

    def __init__(self, debug_info: str = "",
                 startup_transcript: Optional[List[str]] = None) -> None:
        self.core = ShellCore()
        self.debug_info = debug_info
        self.startup_transcript = startup_transcript or []
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self._build_widgets()
        self._show_welcome()

    def _build_widgets(self) -> None:
        """Create output area and input entry."""
        self.output = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            font=(FONT_FAMILY, FONT_SIZE),
            state=tk.DISABLED,
        )
        self.output.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        frame = tk.Frame(self.root)
        frame.pack(fill=tk.X, padx=4, pady=(0, 4))

        tk.Label(frame, text=PROMPT, font=(FONT_FAMILY, FONT_SIZE)).pack(
            side=tk.LEFT
        )
        self.entry = tk.Entry(frame, font=(FONT_FAMILY, FONT_SIZE))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", self._on_enter)
        self.entry.focus_set()

    def _show_welcome(self) -> None:
        """Display welcome banner, debug info, and startup transcript."""
        self._append(
            "VFS Emulator (Stage 2 - Configuration)\n"
            "Commands: ls, cd, exit\n"
        )
        if self.debug_info:
            self._append("--- Debug: launch parameters ---")
            self._append(self.debug_info)
            self._append("--- End debug ---")
        if self.startup_transcript:
            self._append("--- Startup script transcript ---")
            for line in self.startup_transcript:
                self._append(line)
            self._append("--- End startup script ---")

    def _append(self, text: str) -> None:
        """Append text to output area and scroll to end."""
        self.output.configure(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)
        self.output.configure(state=tk.DISABLED)

    def _on_enter(self, _event) -> None:
        """Handle Enter key in input entry."""
        line = self.entry.get()
        self.entry.delete(0, tk.END)
        self._append(PROMPT + line)
        result = self.core.execute(line)
        if result:
            self._append(result)
        if not self.core.running:
            self.root.after(100, self.root.destroy)

    def run(self) -> None:
        """Start the GUI main loop."""
        self.root.mainloop()

def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="vfs_emulator",
        description="VFS Emulator - UNIX-like shell GUI",
    )
    parser.add_argument(
        "--vfs-path",
        default="",
        help="Path to physical VFS directory (Stage 3)",
    )
    parser.add_argument(
        "--startup-script",
        default="",
        help="Path to startup script file",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print all launch parameters to stdout",
    )
    return parser.parse_args(argv)

def format_debug(args: argparse.Namespace) -> str:
    """Build debug string with all launch parameters."""
    return (
        f"vfs_path = {args.vfs_path or '(not set)'}\n"
        f"startup_script = {args.startup_script or '(not set)'}\n"
        f"debug = {args.debug}"
    )

def main(argv: Optional[List[str]] = None) -> int:
    """Application entry point."""
    args = parse_args(argv)
    debug_str = format_debug(args)
    print(debug_str)

    startup_transcript: List[str] = []
    if args.startup_script:
        core = ShellCore()
        runner = StartupRunner(core, args.startup_script)
        try:
            startup_transcript = runner.run()
        except FileNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            startup_transcript = [f"Error: {exc}"]
            core.running = False
        if not core.running:
            for line in startup_transcript:
                print(line)
            return 0
        VfsGui(debug_str, startup_transcript).run()
        return 0

    VfsGui(debug_str).run()
    return 0

if __name__ == "__main__":
    sys.exit(main())
