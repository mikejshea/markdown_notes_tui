from __future__ import annotations

import os
from pathlib import Path
from collections import deque

from textual import events, on
from textual.app import App
from textual.widgets import (
    Button,
    DirectoryTree,
    Tabs,
    TextArea,
)

from .models import DocumentState
from .mixins import (
    AppLayoutMixin,
    DocumentTabsMixin,
    EditorInputMixin,
    EditingActionsMixin,
    FileActionsMixin,
    SearchActionsMixin,
    TableActionsMixin,
    TreeSelectionMixin,
)


class MarkdownNotesApp(
    AppLayoutMixin,
    EditorInputMixin,
    SearchActionsMixin,
    DocumentTabsMixin,
    TreeSelectionMixin,
    FileActionsMixin,
    TableActionsMixin,
    EditingActionsMixin,
    App,
):
    CSS_PATH = str(Path(__file__).resolve().parents[1] / "app.tcss")
    TITLE = "Markdown Notes"
    TOAST_TIMEOUT = 1.4
    RECENT_FOLDERS_MAX = 6
    EDITOR_HISTORY_MAX_CHECKPOINTS = 12
    EDITOR_HISTORY_CHECKPOINT_MAX_CHARS = 80
    INDENT_WIDTH = 4
    INDENT_SPACES = " " * INDENT_WIDTH
    DISTRACTION_FREE_PRIMARY = "ctrl+shift+d"
    DISTRACTION_FREE_SECONDARY = "ctrl+d"
    DISTRACTION_FREE_SHORTCUTS = (DISTRACTION_FREE_PRIMARY, DISTRACTION_FREE_SECONDARY)
    ESCAPE_KEY = "escape"
    TAB_KEY = "tab"
    OUTDENT_KEYS = ("shift+tab", "backtab")
    REDO_KEYS = ("ctrl+shift+z", "ctrl+y")
    ID_TOP_ACTIONS = "top-actions"
    ID_RESOURCE_STACK = "resource-stack"
    ID_CPU_KEY = "cpu-key"
    ID_CPU_VALUE = "cpu-value"
    ID_CPU_SPARK = "cpu-spark"
    ID_MEM_KEY = "mem-key"
    ID_MEM_VALUE = "mem-value"
    ID_MEM_SPARK = "mem-spark"
    ID_MAIN = "main"
    ID_LEFT_PANE = "left-pane"
    ID_TREE_ACTIONS = "tree-actions"
    ID_TREE_ACTIONS_SECONDARY = "tree-actions-secondary"
    ID_TREE_STATUS = "tree-status"
    ID_NOTES_TREE = "notes-tree"
    ID_CENTER_PANE = "center-pane"
    ID_OPEN_TABS = "open-tabs"
    ID_EDITOR = "editor"
    ID_RIGHT_PANE = "right-pane"
    ID_PREVIEW = "preview"
    ID_ACTIONS = "actions"
    ID_ACTIONS_BUTTONS = "actions-buttons"
    ID_ACTIONS_SPACER = "actions-spacer"
    BUTTON_TOGGLE_PREVIEW_ID = "toggle-preview"
    BUTTON_SEARCH_ID = "search"
    BUTTON_CHEAT_SHEET_ID = "cheat-sheet"
    BUTTON_INSERT_TABLE_ID = "insert-table"
    BUTTON_DISTRACTION_FREE_ID = "distraction-free"
    BUTTON_NEW_FILE_ID = "new-file"
    BUTTON_NEW_FOLDER_ID = "new-folder"
    BUTTON_RENAME_ID = "rename-item"
    BUTTON_DELETE_ID = "delete-item"
    BUTTON_EXPORT_PDF_ID = "export-pdf"
    BUTTON_SAVE_ID = "save"
    BUTTON_CANCEL_ID = "cancel"
    BUTTON_CLOSE_TAB_ID = "close-tab"
    BUTTON_QUIT_ID = "quit"
    BUTTON_LABEL_HIDE_PREVIEW = "Hide Preview"
    BUTTON_LABEL_SHOW_PREVIEW = "Show Preview"
    BUTTON_LABEL_SEARCH = "Search"
    BUTTON_LABEL_CHEAT_SHEET = "Cheat Sheet"
    BUTTON_LABEL_INSERT_TABLE = "Insert Table"
    BUTTON_LABEL_DISTRACTION_FREE = "Distraction Free"
    BUTTON_LABEL_NEW_FILE = "New File"
    BUTTON_LABEL_NEW_FOLDER = "New Folder"
    BUTTON_LABEL_RENAME = "Rename"
    BUTTON_LABEL_DELETE = "Delete"
    BUTTON_LABEL_EXPORT_PDF = "PDF"
    BUTTON_LABEL_SAVE = "Save"
    BUTTON_LABEL_CANCEL = "Cancel"
    BUTTON_LABEL_CLOSE_TAB = "Close Tab"
    BUTTON_LABEL_QUIT = "Quit"
    MSG_PREVIEW_SHOWN = "Preview shown"
    MSG_PREVIEW_HIDDEN = "Preview hidden"
    MSG_DISTRACTION_FREE_ENABLED = "Distraction Free enabled — use Ctrl+Shift+D (or Ctrl+D) to go back"
    MSG_DISTRACTION_FREE_DISABLED = "Distraction Free disabled"

    BINDINGS = [
        (DISTRACTION_FREE_PRIMARY, "toggle_distraction_free", "Distraction Free"),
        (DISTRACTION_FREE_SECONDARY, "toggle_distraction_free", "Distraction Free"),
        ("ctrl+tab", "focus_next_widget", "Next Focus"),
        ("ctrl+shift+tab", "focus_previous_widget", "Previous Focus"),
        ("ctrl+c", "editor_copy", "Copy"),
        ("ctrl+x", "editor_cut", "Cut"),
        ("ctrl+v", "editor_paste", "Paste"),
        ("ctrl+a", "editor_select_all", "Select All"),
        ("ctrl+z", "editor_undo", "Undo"),
        ("ctrl+shift+z", "editor_redo", "Redo"),
        ("ctrl+s", "save_current", "Save"),
        ("ctrl+r", "cancel_current", "Cancel"),
        ("ctrl+w", "close_tab", "Close Tab"),
        ("ctrl+p", "toggle_preview", "Toggle Preview"),
        ("ctrl+q", "quit_app", "Quit"),
        ("ctrl+k", "open_global_search", "Search"),
        ("ctrl+shift+m", "open_cheat_sheet", "Cheat Sheet"),
        ("ctrl+n", "new_file", "New File"),
        ("ctrl+shift+n", "new_folder", "New Folder"),
        ("ctrl+t", "insert_table", "Insert Table"),
        ("f2", "rename_selected", "Rename"),
        ("shift+delete", "delete_selected", "Delete"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.notes_dir = Path.home().resolve()
        self.documents: dict[str, DocumentState] = {}
        self.key_to_tab_id: dict[str, str] = {}
        self.tab_id_to_key: dict[str, str] = {}
        self.active_key: str | None = None
        self.selected_tree_path = self.notes_dir
        self.preview_visible = True
        self.distraction_free = False
        self.process = None
        try:
            import psutil

            self.process = psutil.Process(os.getpid())
        except ImportError:  # pragma: no cover
            pass
        self.cpu_history: deque[float] = deque(maxlen=40)
        self.memory_history_mb: deque[float] = deque(maxlen=40)

    @on(DirectoryTree.FileSelected)
    def on_tree_file_selected(self, event: DirectoryTree.FileSelected) -> None:
        self.handle_tree_file_selected(Path(event.path))

    @on(DirectoryTree.DirectorySelected)
    def on_tree_directory_selected(self, event: DirectoryTree.DirectorySelected) -> None:
        self.handle_tree_directory_selected(Path(event.path))

    @on(Tabs.TabActivated)
    def on_tabs_tab_activated(self, event: Tabs.TabActivated) -> None:
        self.handle_tab_activated(event.tab.id)
        self._update_status_hints()

    @on(TextArea.Changed)
    def on_editor_text_changed(self) -> None:
        self.handle_editor_changed()
        self._update_status_hints()

    @on(TextArea.SelectionChanged)
    def on_editor_selection_changed(self) -> None:
        self.handle_editor_selection_changed()
        self._update_status_hints()

    def on_key(self, event: events.Key) -> None:
        if self._handle_global_key(event):
            return

        focused = self.screen.focused
        if not isinstance(focused, TextArea) or focused.id != self.ID_EDITOR:
            return

        self._handle_editor_key(event, focused)

    @on(Button.Pressed)
    def on_button_pressed(self, event: Button.Pressed) -> None:
        self._dispatch_button_action(event.button.id)
