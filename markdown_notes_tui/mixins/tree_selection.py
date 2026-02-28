from __future__ import annotations

from pathlib import Path

from textual.widgets import DirectoryTree, Label


class TreeSelectionMixin:
    def _set_selected_tree_path(self, path: Path) -> None:
        self.selected_tree_path = path.resolve()
        self._update_tree_status()

    def _update_tree_status(self) -> None:
        status = self.query_one("#tree-status", Label)
        selected = self.selected_tree_path
        root_label = f"{self.notes_dir.name}/"
        try:
            relative = selected.relative_to(self.notes_dir)
            display = root_label if str(relative) == "." else f"{root_label}{relative.as_posix()}"
        except ValueError:
            display = selected.as_posix()
        status.update(f"Selected: {display}")

    def handle_tree_file_selected(self, path: Path) -> None:
        self._set_selected_tree_path(path)
        if path.is_file() and path.suffix.lower() == ".md":
            self._open_document(path)

    def handle_tree_directory_selected(self, path: Path) -> None:
        self._set_selected_tree_path(path)

    def _target_directory(self) -> Path:
        target = self.selected_tree_path.resolve()
        if not target.exists():
            return self.notes_dir
        return target if target.is_dir() else target.parent

    def _refresh_tree(self) -> None:
        self.query_one("#notes-tree", DirectoryTree).reload()
