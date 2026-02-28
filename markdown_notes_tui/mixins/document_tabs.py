from __future__ import annotations

import gc
from hashlib import sha1
from pathlib import Path

from textual.widgets import Markdown, Tab, Tabs, TextArea

from ..models import DocumentState


class DocumentTabsMixin:
    def _clear_editor_history(self) -> None:
        editor = self.query_one("#editor", TextArea)
        history = getattr(editor, "history", None)
        if history is not None:
            if hasattr(history, "max_checkpoints"):
                history.max_checkpoints = self.EDITOR_HISTORY_MAX_CHECKPOINTS
            if hasattr(history, "checkpoint_max_characters"):
                history.checkpoint_max_characters = self.EDITOR_HISTORY_CHECKPOINT_MAX_CHARS
        clear = getattr(history, "clear", None)
        if callable(clear):
            clear()

    def _path_key(self, path: Path) -> str:
        return str(path.resolve())

    def _tab_label(self, path: Path, dirty: bool) -> str:
        return f"{path.name}{'*' if dirty else ''}"

    def _ensure_tab_id(self, key: str) -> str:
        existing = self.key_to_tab_id.get(key)
        if existing is not None:
            return existing

        tab_id = f"tab-{sha1(key.encode('utf-8')).hexdigest()[:12]}"
        self.key_to_tab_id[key] = tab_id
        self.tab_id_to_key[tab_id] = key
        return tab_id

    def _open_document(self, path: Path) -> None:
        key = self._path_key(path)
        tabs = self.query_one("#open-tabs", Tabs)
        tab_id = self._ensure_tab_id(key)

        if key not in self.documents:
            text = path.read_text(encoding="utf-8") if path.exists() else ""
            self.documents[key] = DocumentState(path=path, saved_text=text, edited_text=text)
            tabs.add_tab(Tab(self._tab_label(path, False), id=tab_id))

        tabs.active = tab_id
        self._activate_document(key)

    def _activate_document(self, key: str | None) -> None:
        self.active_key = key
        editor = self.query_one("#editor", TextArea)
        preview = self.query_one("#preview", Markdown)

        if key is None or key not in self.documents:
            editor.text = ""
            self._clear_editor_history()
            preview.update("Select a markdown file from the tree.")
            self._update_status_hints()
            return

        doc = self.documents[key]
        editor.text = doc.edited_text
        self._clear_editor_history()
        preview.update(doc.edited_text)
        self._update_status_hints()

    def _refresh_active_tab_label(self) -> None:
        if self.active_key is None:
            return

        tabs = self.query_one("#open-tabs", Tabs)
        doc = self.documents[self.active_key]
        tab_id = self.key_to_tab_id.get(self.active_key)
        if tab_id is None:
            return
        tab = tabs.get_tab(tab_id)
        if tab is not None:
            dirty = doc.edited_text != doc.saved_text
            tab.label = self._tab_label(doc.path, dirty)

    def handle_tab_activated(self, tab_id: str | None) -> None:
        if tab_id is None:
            self._activate_document(None)
            return
        self._activate_document(self.tab_id_to_key.get(tab_id))

    def action_close_tab(self) -> None:
        self._close_current_tab()

    def _close_document(self, key: str) -> None:
        tabs = self.query_one("#open-tabs", Tabs)
        tab_id = self.key_to_tab_id.pop(key, None)
        if tab_id is not None:
            tabs.remove_tab(tab_id)
            self.tab_id_to_key.pop(tab_id, None)
        self.documents.pop(key, None)
        gc.collect()
        if self.active_key == key:
            next_key = self.tab_id_to_key.get(tabs.active) if tabs.active is not None else None
            self._activate_document(next_key)

    def _close_current_tab(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            self._toast("No open tab to close", severity="warning")
            return

        path_name = self.documents[self.active_key].path.name
        self._close_document(self.active_key)
        self._toast(f"Closed {path_name}")

    def _retarget_open_document(self, old_path: Path, new_path: Path) -> None:
        old_key = self._path_key(old_path)
        if old_key not in self.documents:
            return

        tabs = self.query_one("#open-tabs", Tabs)
        doc = self.documents.pop(old_key)
        doc.path = new_path
        new_key = self._path_key(new_path)
        self.documents[new_key] = doc
        tab_id = self.key_to_tab_id.pop(old_key, None)
        if tab_id is not None:
            self.key_to_tab_id[new_key] = tab_id
            self.tab_id_to_key[tab_id] = new_key
            tab = tabs.get_tab(tab_id)
            if tab is not None:
                dirty = doc.edited_text != doc.saved_text
                tab.label = self._tab_label(new_path, dirty)

        if self.active_key == old_key:
            self._activate_document(new_key)

    def _close_open_documents_under(self, target: Path) -> None:
        to_close = [
            key
            for key, doc in self.documents.items()
            if doc.path == target or doc.path.is_relative_to(target)
        ]
        for key in to_close:
            self._close_document(key)
