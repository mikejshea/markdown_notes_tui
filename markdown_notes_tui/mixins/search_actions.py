from __future__ import annotations

from pathlib import Path

from textual.widgets import TextArea

from ..dialogs import GlobalSearchPrompt


class SearchActionsMixin:
    def action_open_global_search(self) -> None:
        self.push_screen(GlobalSearchPrompt(self.notes_dir), self._open_search_result)

    def _open_search_result(self, result: tuple[str, int, int] | None) -> None:
        if result is None:
            return

        raw_path, line_number, column = result
        path = Path(raw_path).resolve()
        if not path.exists() or not path.is_file():
            self._toast("Search result file no longer exists", severity="warning")
            return

        self._open_document(path)
        self._set_selected_tree_path(path)

        editor = self.query_one("#editor", TextArea)
        target = (max(0, line_number - 1), max(0, column - 1))
        editor.move_cursor(target)
        self._update_status_hints()
        self._toast(f"Opened {path.name}:{line_number}")
