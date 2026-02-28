from __future__ import annotations

import json
from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Button,
    Footer,
    Header,
    Label,
    Markdown,
    Sparkline,
    Tabs,
    TextArea,
)

from ..dialogs import FolderPickerPrompt
from ..widgets import MarkdownDirectoryTree

try:
    import psutil
except ImportError:  # pragma: no cover
    psutil = None


class AppLayoutMixin:
    def _format_bytes(self, size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes} B"
        if size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        return f"{size_bytes / (1024 * 1024):.1f} MB"

    def _display_root(self) -> str:
        home = Path.home().resolve()
        root = self.notes_dir.resolve()
        try:
            return f"~/{root.relative_to(home).as_posix()}"
        except ValueError:
            return root.as_posix()

    def _update_status_hints(self) -> None:
        status_label = self.query_one(f"#{self.ID_ACTIONS_SPACER}", Label)

        size_display = "--"
        line_display = "--"
        col_display = "--"

        if self.active_key is not None and self.active_key in self.documents:
            doc = self.documents[self.active_key]
            size_display = self._format_bytes(len(doc.edited_text.encode("utf-8")))

            editor = self.query_one(f"#{self.ID_EDITOR}", TextArea)
            row, col = editor.cursor_location
            line_display = str(row + 1)
            col_display = str(col + 1)

        status_label.update(
            f"Root: {self._display_root()}  |  Size: {size_display}  |  Ln {line_display}, Col {col_display}"
        )

    def _recent_folders_file(self) -> Path:
        return Path.home() / ".markdown_notes_tui_recent_folders.json"

    def _load_recent_folders(self) -> list[Path]:
        recent_file = self._recent_folders_file()
        if not recent_file.exists():
            return []

        try:
            data = json.loads(recent_file.read_text(encoding="utf-8"))
        except Exception:
            return []

        if not isinstance(data, list):
            return []

        folders: list[Path] = []
        for raw in data:
            if not isinstance(raw, str):
                continue
            path = Path(raw).expanduser().resolve()
            if path.exists() and path.is_dir() and path not in folders:
                folders.append(path)

        return folders[: self.RECENT_FOLDERS_MAX]

    def _save_recent_folders(self, folders: list[Path]) -> None:
        recent_file = self._recent_folders_file()
        payload = [str(folder.resolve()) for folder in folders[: self.RECENT_FOLDERS_MAX]]
        try:
            recent_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _record_recent_folder(self, folder: Path) -> None:
        resolved = folder.resolve()
        folders = [path for path in self._load_recent_folders() if path != resolved]
        folders.insert(0, resolved)
        self._save_recent_folders(folders)

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id=self.ID_TOP_ACTIONS):
            with Vertical(id=self.ID_RESOURCE_STACK):
                with Horizontal(classes="resource-row"):
                    yield Label("CPU", id=self.ID_CPU_KEY)
                    yield Label("--.-%", id=self.ID_CPU_VALUE)
                    yield Sparkline(data=[0, 100], id=self.ID_CPU_SPARK)
                with Horizontal(classes="resource-row"):
                    yield Label("MEM", id=self.ID_MEM_KEY)
                    yield Label("----.- MB", id=self.ID_MEM_VALUE)
                    yield Sparkline(data=[0, 100], id=self.ID_MEM_SPARK)
            yield Button(self.BUTTON_LABEL_HIDE_PREVIEW, id=self.BUTTON_TOGGLE_PREVIEW_ID)
            yield Button(self.BUTTON_LABEL_SEARCH, id=self.BUTTON_SEARCH_ID)
            yield Button(self.BUTTON_LABEL_CHEAT_SHEET, id=self.BUTTON_CHEAT_SHEET_ID)
            yield Button(self.BUTTON_LABEL_INSERT_TABLE, id=self.BUTTON_INSERT_TABLE_ID)
            yield Button(self.BUTTON_LABEL_DISTRACTION_FREE, id=self.BUTTON_DISTRACTION_FREE_ID)
        with Horizontal(id=self.ID_MAIN):
            with Vertical(id=self.ID_LEFT_PANE):
                with Horizontal(id=self.ID_TREE_ACTIONS):
                    yield Button(self.BUTTON_LABEL_NEW_FILE, id=self.BUTTON_NEW_FILE_ID, variant="primary")
                    yield Button(self.BUTTON_LABEL_NEW_FOLDER, id=self.BUTTON_NEW_FOLDER_ID, variant="primary")
                with Horizontal(id=self.ID_TREE_ACTIONS_SECONDARY):
                    yield Button(self.BUTTON_LABEL_RENAME, id=self.BUTTON_RENAME_ID, variant="primary")
                    yield Button(self.BUTTON_LABEL_DELETE, id=self.BUTTON_DELETE_ID, variant="error")
                yield Label("Selected: notes/", id=self.ID_TREE_STATUS)
                yield MarkdownDirectoryTree(str(self.notes_dir), id=self.ID_NOTES_TREE)
            with Vertical(id=self.ID_CENTER_PANE):
                yield Tabs(id=self.ID_OPEN_TABS)
                yield TextArea("", id=self.ID_EDITOR)
            with Vertical(id=self.ID_RIGHT_PANE):
                yield Markdown("Select a markdown file from the tree.", id=self.ID_PREVIEW)
        with Vertical(id=self.ID_ACTIONS):
            with Horizontal(id=self.ID_ACTIONS_BUTTONS):
                yield Button(self.BUTTON_LABEL_EXPORT_PDF, id=self.BUTTON_EXPORT_PDF_ID, variant="warning")
                yield Button(self.BUTTON_LABEL_SAVE, id=self.BUTTON_SAVE_ID, variant="success")
                yield Button(self.BUTTON_LABEL_CANCEL, id=self.BUTTON_CANCEL_ID, variant="warning")
                yield Button(self.BUTTON_LABEL_CLOSE_TAB, id=self.BUTTON_CLOSE_TAB_ID, variant="primary")
                yield Button(self.BUTTON_LABEL_QUIT, id=self.BUTTON_QUIT_ID, variant="error")
            yield Label("", id=self.ID_ACTIONS_SPACER)
        yield Footer()

    def on_mount(self) -> None:
        editor = self.query_one(f"#{self.ID_EDITOR}", TextArea)
        preview = self.query_one(f"#{self.ID_PREVIEW}", Markdown)
        right_pane = self.query_one(f"#{self.ID_RIGHT_PANE}", Vertical)
        editor.language = "markdown"
        right_pane.show_vertical_scrollbar = False
        right_pane.show_horizontal_scrollbar = False
        preview.show_vertical_scrollbar = False
        preview.show_horizontal_scrollbar = False
        self._set_selected_tree_path(self.notes_dir)
        self._apply_preview_visibility()
        self._update_status_hints()
        if self.process is not None:
            self.process.cpu_percent(interval=None)
        self._update_resource_stats()
        self.set_interval(1.0, self._update_resource_stats)
        self.set_interval(0.12, self._sync_preview_with_editor_cursor)
        self.call_after_refresh(self._prompt_for_notes_folder)

    def _prompt_for_notes_folder(self) -> None:
        documents = Path.home() / "Documents"
        recent_folders = self._load_recent_folders()
        self.push_screen(
            FolderPickerPrompt(
                Path.home(),
                default_selected_path=documents,
                recent_folders=recent_folders,
            ),
            self._apply_selected_notes_folder,
        )

    def _apply_selected_notes_folder(self, selected_path: Path | None) -> None:
        if selected_path is None:
            self.exit()
            return

        folder = selected_path.resolve()
        if not folder.exists() or not folder.is_dir():
            self._toast("Please select a valid folder", severity="warning")
            self.call_after_refresh(self._prompt_for_notes_folder)
            return

        self.notes_dir = folder
        tree = self.query_one(f"#{self.ID_NOTES_TREE}", MarkdownDirectoryTree)
        tree.path = folder
        tree.reload()
        self._set_selected_tree_path(folder)
        self._update_status_hints()
        self._record_recent_folder(folder)
        self._toast(f"Opened {folder}")

    def _update_resource_stats(self) -> None:
        cpu_value = self.query_one(f"#{self.ID_CPU_VALUE}", Label)
        mem_value = self.query_one(f"#{self.ID_MEM_VALUE}", Label)
        cpu_spark = self.query_one(f"#{self.ID_CPU_SPARK}", Sparkline)
        mem_spark = self.query_one(f"#{self.ID_MEM_SPARK}", Sparkline)
        if self.process is None:
            cpu_value.update("n/a")
            mem_value.update("n/a")
            cpu_value.set_class(False, "stats-low")
            cpu_value.set_class(False, "stats-medium")
            cpu_value.set_class(False, "stats-high")
            cpu_spark.data = [0, 100]
            mem_spark.data = [0, 100]
            return

        cpu_percent = self.process.cpu_percent(interval=None)
        memory_mb = self.process.memory_info().rss / (1024 * 1024)
        memory_percent = psutil.virtual_memory().percent if psutil is not None else 0
        self.cpu_history.append(cpu_percent)
        self.memory_history_mb.append(memory_percent)
        cpu_value.update(f"{cpu_percent:6.1f}%")
        mem_value.update(f"{memory_mb:8.1f} MB")
        cpu_value.set_class(0 <= cpu_percent < 50, "stats-low")
        cpu_value.set_class(50 <= cpu_percent < 75, "stats-medium")
        cpu_value.set_class(cpu_percent >= 75, "stats-high")
        cpu_spark.set_class(0 <= cpu_percent < 50, "spark-low")
        cpu_spark.set_class(50 <= cpu_percent < 75, "spark-medium")
        cpu_spark.set_class(cpu_percent >= 75, "spark-high")
        cpu_spark.data = [0, *list(self.cpu_history), 100]
        mem_spark.data = [0, *list(self.memory_history_mb), 100]

    def action_toggle_preview(self) -> None:
        self.preview_visible = not self.preview_visible
        self._apply_preview_visibility()
        self._toast(self.MSG_PREVIEW_SHOWN if self.preview_visible else self.MSG_PREVIEW_HIDDEN)

    def action_toggle_distraction_free(self) -> None:
        self.distraction_free = not self.distraction_free
        self._apply_distraction_free_mode()
        if self.distraction_free:
            self._toast(self.MSG_DISTRACTION_FREE_ENABLED)
        else:
            self._toast(self.MSG_DISTRACTION_FREE_DISABLED)

    def _apply_distraction_free_mode(self) -> None:
        self.screen.set_class(self.distraction_free, "distraction-free")
        editor = self.query_one(f"#{self.ID_EDITOR}", TextArea)
        editor.focus()

    def _apply_preview_visibility(self) -> None:
        self.screen.set_class(not self.preview_visible, "preview-hidden")
        toggle_button = self.query_one(f"#{self.BUTTON_TOGGLE_PREVIEW_ID}", Button)
        toggle_button.label = self.BUTTON_LABEL_HIDE_PREVIEW if self.preview_visible else self.BUTTON_LABEL_SHOW_PREVIEW

    def _toast(self, message: str, severity: str = "information") -> None:
        self.notify(message, severity=severity, timeout=self.TOAST_TIMEOUT)
