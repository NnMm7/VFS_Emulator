"""In-memory Virtual File System loaded from a physical directory.

All operations are performed in memory. The source directory on disk is
read once at load time and is not modified.
"""

import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional

class VfsError(Exception):
    """Base error for VFS operations."""

class VfsNotFoundError(VfsError):
    """Raised when VFS source path does not exist."""

class VfsFormatError(VfsError):
    """Raised when VFS source is not a valid directory."""

@dataclass
class VfsNode:
    """In-memory representation of a file or directory."""

    name: str
    is_dir: bool
    content: str = ""
    children: Dict[str, "VfsNode"] = field(default_factory=dict)

class VirtualFileSystem:
    """In-memory VFS with a current working directory."""

    def __init__(self, root: VfsNode) -> None:
        self.root = root
        self.cwd: List[str] = []

    @classmethod
    def from_directory(cls, path: str) -> "VirtualFileSystem":
        """Load VFS from a physical directory into memory."""
        if not path:
            raise VfsNotFoundError("VFS path is empty")
        if not os.path.exists(path):
            raise VfsNotFoundError(f"VFS path not found: {path}")
        if not os.path.isdir(path):
            raise VfsFormatError(f"VFS path is not a directory: {path}")
        root = cls._read_dir(path, os.path.basename(os.path.abspath(path)))
        return cls(root)

    @classmethod
    def _read_dir(cls, path: str, name: str) -> VfsNode:
        """Recursively read a directory into VfsNode tree."""
        node = VfsNode(name=name, is_dir=True)
        try:
            entries = sorted(os.listdir(path))
        except OSError as exc:
            raise VfsFormatError(f"Cannot read directory: {exc}") from exc
        for entry in entries:
            full = os.path.join(path, entry)
            if os.path.isdir(full):
                node.children[entry] = cls._read_dir(full, entry)
            else:
                try:
                    with open(
                        full, "r", encoding="utf-8", errors="replace"
                    ) as fh:
                        content = fh.read()
                except OSError:
                    content = ""
                node.children[entry] = VfsNode(
                    name=entry, is_dir=False, content=content
                )
        return node

    def _node_at(self, stack: List[str]) -> VfsNode:
        """Return node at given stack of directory names."""
        current = self.root
        for part in stack:
            current = current.children[part]
        return current

    def _resolve(self, path: str) -> Optional[VfsNode]:
        """Resolve a path (absolute or relative) to a node."""
        if not path or path == ".":
            return self._node_at(self.cwd)
        parts = [p for p in path.split("/") if p and p != "."]
        if path.startswith("/"):
            current = self.root
            stack: List[str] = []
        else:
            current = self._node_at(self.cwd)
            stack = list(self.cwd)
        for part in parts:
            if part == "..":
                if stack:
                    stack.pop()
                current = self._node_at(stack)
                continue
            if not current.is_dir or part not in current.children:
                return None
            current = current.children[part]
            stack.append(part)
        return current

    def list_dir(self, path: str = "") -> List[str]:
        """Return sorted list of names in directory."""
        node = self._resolve(path)
        if node is None:
            raise VfsError(f"ls: cannot access '{path}': No such file")
        if not node.is_dir:
            return [node.name]
        return sorted(node.children.keys())

    def change_dir(self, path: str) -> None:
        """Change current working directory."""
        node = self._resolve(path)
        if node is None:
            raise VfsError(f"cd: no such file or directory: {path}")
        if not node.is_dir:
            raise VfsError(f"cd: not a directory: {path}")
        if path.startswith("/"):
            self.cwd = [p for p in path.split("/") if p and p != "."]
        else:
            new_stack = list(self.cwd)
            for part in path.split("/"):
                if not part or part == ".":
                    continue
                if part == "..":
                    if new_stack:
                        new_stack.pop()
                else:
                    new_stack.append(part)
            self.cwd = new_stack

    def get_cwd(self) -> str:
        """Return current working directory as a string."""
        return "/" + "/".join(self.cwd)

    def read_file(self, path: str) -> str:
        """Return content of a file."""
        node = self._resolve(path)
        if node is None:
            raise VfsError(f"cat: {path}: No such file")
        if node.is_dir:
            raise VfsError(f"cat: {path}: Is a directory")
        return node.content
