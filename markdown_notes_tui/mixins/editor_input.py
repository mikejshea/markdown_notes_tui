from __future__ import annotations

from textual import events
from textual.widgets import TextArea


class EditorInputMixin:
    def action_editor_copy(self) -> None:
        self._run_editor_action("action_copy")

    def action_editor_paste(self) -> None:
        self._run_editor_action("action_paste")

    def action_editor_select_all(self) -> None:
        self._run_editor_action("action_select_all")

    def action_editor_cut(self) -> None:
        self._run_editor_action("action_cut")

    def action_editor_undo(self) -> None:
        self._run_editor_action("action_undo")

    def action_editor_redo(self) -> None:
        self._run_editor_action("action_redo")

    def action_focus_next_widget(self) -> None:
        self.action_focus_next()

    def action_focus_previous_widget(self) -> None:
        self.action_focus_previous()

    def _ordered_selection(self, editor: TextArea) -> tuple[tuple[int, int], tuple[int, int]]:
        start = editor.selection.start
        end = editor.selection.end
        return (start, end) if start <= end else (end, start)

    def _selected_line_range(self, editor: TextArea) -> tuple[int, int] | None:
        start, end = self._ordered_selection(editor)
        if start == end:
            return None

        start_row = start[0]
        end_row = end[0]
        if end[1] == 0 and end_row > start_row:
            end_row -= 1
        return start_row, end_row

    def _indent_selected_lines(self, editor: TextArea) -> bool:
        line_range = self._selected_line_range(editor)
        if line_range is None:
            return False

        start_row, end_row = line_range
        lines = editor.text.split("\n")
        updated_lines = [f"{self.INDENT_SPACES}{line}" for line in lines[start_row : end_row + 1]]
        replacement = "\n".join(updated_lines)

        editor.replace(replacement, (start_row, 0), (end_row, len(lines[end_row])))
        editor.selection = ((start_row, 0), (end_row, len(updated_lines[-1])))
        return True

    def _outdent_selected_lines(self, editor: TextArea) -> bool:
        line_range = self._selected_line_range(editor)
        if line_range is None:
            return False

        start_row, end_row = line_range
        lines = editor.text.split("\n")
        changed = False
        updated_lines: list[str] = []

        for line in lines[start_row : end_row + 1]:
            spaces = len(line) - len(line.lstrip(" "))
            remove_count = min(self.INDENT_WIDTH, spaces)
            if remove_count > 0:
                changed = True
            updated_lines.append(line[remove_count:])

        if not changed:
            return True

        replacement = "\n".join(updated_lines)
        editor.replace(replacement, (start_row, 0), (end_row, len(lines[end_row])))
        editor.selection = ((start_row, 0), (end_row, len(updated_lines[-1])))
        return True

    def _outdent_current_line(self, editor: TextArea) -> bool:
        row, col = editor.cursor_location
        line_obj = editor.get_line(row)
        line = line_obj.plain if hasattr(line_obj, "plain") else str(line_obj)
        spaces = len(line) - len(line.lstrip(" "))
        remove_count = min(self.INDENT_WIDTH, spaces)
        if remove_count == 0:
            return False

        updated_line = line[remove_count:]
        editor.replace(updated_line, (row, 0), (row, len(line)))
        editor.move_cursor((row, max(0, col - remove_count)))
        return True

    def _run_editor_action(self, action_name: str) -> None:
        try:
            editor = self.screen.query_one(f"#{self.ID_EDITOR}", TextArea)
        except Exception:
            return

        action = getattr(editor, action_name, None)
        if callable(action):
            action()

    def _handle_global_key(self, event: events.Key) -> bool:
        if event.key in self.DISTRACTION_FREE_SHORTCUTS:
            self.action_toggle_distraction_free()
            event.stop()
            event.prevent_default()
            return True

        if event.key == self.ESCAPE_KEY and self.distraction_free:
            self.action_toggle_distraction_free()
            event.stop()
            event.prevent_default()
            return True

        return False

    def _handle_editor_key(self, event: events.Key, editor: TextArea) -> bool:
        key = event.key

        if key == "ctrl+k":
            self.action_open_global_search()
            event.stop()
            event.prevent_default()
            return True

        if key == self.TAB_KEY:
            if self._indent_selected_lines(editor):
                event.stop()
                event.prevent_default()
                return True
            editor.insert(self.INDENT_SPACES)
            event.stop()
            event.prevent_default()
            return True

        if key in self.OUTDENT_KEYS:
            if self._outdent_selected_lines(editor) or self._outdent_current_line(editor):
                event.stop()
                event.prevent_default()
                return True

        action_map = {
            "ctrl+a": editor.action_select_all,
            "ctrl+c": editor.action_copy,
            "ctrl+v": editor.action_paste,
            "ctrl+x": editor.action_cut,
            "ctrl+z": editor.action_undo,
            self.REDO_KEYS[0]: editor.action_redo,
            self.REDO_KEYS[1]: editor.action_redo,
        }

        action = action_map.get(key)
        if action is None:
            return False

        action()
        event.stop()
        event.prevent_default()
        return True

    def _dispatch_button_action(self, button_id: str | None) -> bool:
        action_map = {
            self.BUTTON_SAVE_ID: self.action_save_current,
            self.BUTTON_CANCEL_ID: self.action_cancel_current,
            self.BUTTON_TOGGLE_PREVIEW_ID: self.action_toggle_preview,
            self.BUTTON_SEARCH_ID: self.action_open_global_search,
            self.BUTTON_CHEAT_SHEET_ID: self.action_open_cheat_sheet,
            self.BUTTON_CLOSE_TAB_ID: self.action_close_tab,
            self.BUTTON_EXPORT_PDF_ID: self.action_export_pdf,
            self.BUTTON_QUIT_ID: self.action_quit_app,
            self.BUTTON_NEW_FILE_ID: self.action_new_file,
            self.BUTTON_NEW_FOLDER_ID: self.action_new_folder,
            self.BUTTON_RENAME_ID: self.action_rename_selected,
            self.BUTTON_DELETE_ID: self.action_delete_selected,
            self.BUTTON_INSERT_TABLE_ID: self.action_insert_table,
            self.BUTTON_DISTRACTION_FREE_ID: self.action_toggle_distraction_free,
        }
        action = action_map.get(button_id)
        if action is None:
            return False
        action()
        return True
