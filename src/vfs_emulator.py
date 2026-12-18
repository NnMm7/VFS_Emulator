"""VFS Emulator - Stage 1: REPL with GUI.

Minimal prototype of a UNIX-like shell emulator with a graphical
interface. Implements command parser with quoted arguments, stub
commands (ls, cd), exit, and error handling.
"""
import shlex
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
        """Parse a command line into (command, args).

        Supports single and double quotes. Raises ValueError on
        unbalanced quotes.
        """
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

class VfsGui:
    """Tkinter GUI for the VFS emulator."""

    def __init__(self) -> None:
        self.core = ShellCore()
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
        """Display welcome banner."""
        self._append(
            "VFS Emulator (Stage 1 - REPL prototype)\n"
            "Commands: ls, cd, exit\n"
        )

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

def main() -> None:
    """Application entry point."""
    VfsGui().run()

if __name__ == "__main__":
    main()