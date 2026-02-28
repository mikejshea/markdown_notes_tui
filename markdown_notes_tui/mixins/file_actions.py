from __future__ import annotations

import shutil

from ..dialogs import ConfirmPrompt, NamePrompt


class FileActionsMixin:
    def action_new_file(self) -> None:
        self.push_screen(NamePrompt("New file name", "note.md"), self._create_new_file)

    def action_new_folder(self) -> None:
        self.push_screen(NamePrompt("New folder name", "folder-name"), self._create_new_folder)

    def action_rename_selected(self) -> None:
        selected = self.selected_tree_path.resolve()
        if selected == self.notes_dir:
            self._toast("The root notes folder cannot be renamed", severity="warning")
            return
        if not selected.exists():
            self._toast("Select an existing file or folder to rename", severity="warning")
            return

        self.push_screen(
            NamePrompt("Rename to", selected.name, action_label="Rename"),
            self._rename_selected,
        )

    def action_delete_selected(self) -> None:
        selected = self.selected_tree_path.resolve()
        if selected == self.notes_dir:
            self._toast("The root notes folder cannot be deleted", severity="warning")
            return
        if not selected.exists():
            self._toast("Select an existing file or folder to delete", severity="warning")
            return

        kind = "folder" if selected.is_dir() else "file"
        self.push_screen(
            ConfirmPrompt(f"Delete {kind} '{selected.name}'?"),
            self._delete_selected,
        )

    def _rename_selected(self, value: str | None) -> None:
        if not value:
            return

        new_name = value.strip()
        if not new_name:
            self._toast("Name cannot be empty", severity="warning")
            return

        source = self.selected_tree_path.resolve()
        if source == self.notes_dir:
            self._toast("The root notes folder cannot be renamed", severity="warning")
            return
        if not source.exists():
            self._toast("Selected file or folder no longer exists", severity="warning")
            return

        destination = source.with_name(new_name)
        if source.is_file() and not destination.suffix:
            destination = destination.with_suffix(source.suffix)

        if destination.exists():
            self._toast("A file or folder with that name already exists", severity="error")
            return

        source.rename(destination)

        if source.is_file():
            self._retarget_open_document(source, destination)
        else:
            to_retarget = [
                doc.path
                for doc in self.documents.values()
                if doc.path == source or doc.path.is_relative_to(source)
            ]
            for old_doc_path in sorted(to_retarget, key=lambda p: len(p.parts)):
                relative = old_doc_path.relative_to(source)
                self._retarget_open_document(old_doc_path, destination / relative)

        self._set_selected_tree_path(destination)
        self._refresh_tree()
        self._toast(f"Renamed to {destination.name}")

    def _delete_selected(self, confirmed: bool) -> None:
        if not confirmed:
            return

        target = self.selected_tree_path.resolve()
        if target == self.notes_dir:
            self._toast("The root notes folder cannot be deleted", severity="warning")
            return
        if not target.exists():
            self._toast("Selected file or folder no longer exists", severity="warning")
            return

        if target.is_file():
            self._close_open_documents_under(target)
            target.unlink(missing_ok=True)
        else:
            self._close_open_documents_under(target)
            shutil.rmtree(target)

        self._set_selected_tree_path(target.parent if target.parent.exists() else self.notes_dir)
        self._refresh_tree()
        self._toast(f"Deleted {target.name}")

    def _create_new_file(self, value: str | None) -> None:
        if not value:
            return

        name = value.strip()
        if not name:
            self._toast("File name cannot be empty", severity="warning")
            return

        if not name.lower().endswith(".md"):
            name = f"{name}.md"

        target_path = self._target_directory() / name
        if target_path.exists():
            if target_path.is_file():
                self._open_document(target_path)
                self._toast(f"Opened existing file {target_path.name}")
            else:
                self._toast("A folder with that name already exists", severity="error")
            return

        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text("", encoding="utf-8")
        self._set_selected_tree_path(target_path)
        self._refresh_tree()
        self._open_document(target_path)
        self._toast(f"Created {target_path.name}")

    def _create_new_folder(self, value: str | None) -> None:
        if not value:
            return

        name = value.strip()
        if not name:
            self._toast("Folder name cannot be empty", severity="warning")
            return

        target_path = self._target_directory() / name
        if target_path.exists():
            self._toast("A file or folder with that name already exists", severity="error")
            return

        target_path.mkdir(parents=True, exist_ok=False)
        self._set_selected_tree_path(target_path)
        self._refresh_tree()
        self._toast(f"Created folder {target_path.name}")
