from __future__ import annotations

from pathlib import Path
from typing import Optional

from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, DirectoryTree, Label

from .widgets import FolderOnlyDirectoryTree


class FolderPickerPrompt(ModalScreen[Optional[Path]]):
    DEFAULT_CSS = """
    FolderPickerPrompt {
        align: left top;
    }

    #folder-picker-dialog {
        width: 1fr;
        height: 1fr;
        border: solid $primary;
        background: $surface;
        padding: 0 1;
        layout: vertical;
    }

    #folder-picker-title {
        height: 1;
    }

    #folder-picker-recent-label {
        height: 1;
        color: $text-muted;
    }

    #folder-picker-recent {
        height: auto;
        layout: horizontal;
    }

    #folder-picker-recent Button {
        margin-right: 1;
    }

    #folder-picker-tree {
        height: 1fr;
        margin-top: 0;
    }

    #folder-picker-actions {
        dock: bottom;
        height: 3;
        margin-top: 0;
        align: right middle;
    }

    #folder-picker-actions Button {
        margin-left: 1;
    }
    """

    def __init__(
        self,
        start_path: Path,
        default_selected_path: Path | None = None,
        recent_folders: list[Path] | None = None,
    ) -> None:
        super().__init__()
        self.start_path = start_path.resolve()
        fallback = self.start_path
        if default_selected_path is not None:
            default_resolved = default_selected_path.resolve()
            if default_resolved.exists() and default_resolved.is_dir():
                fallback = default_resolved
        self.selected_path = fallback
        self.recent_folders = [folder.resolve() for folder in (recent_folders or [])]

    def compose(self) -> ComposeResult:
        with Vertical(id="folder-picker-dialog"):
            yield Label("Choose a folder to open", id="folder-picker-title")
            if self.recent_folders:
                yield Label("Recent folders", id="folder-picker-recent-label")
                with Horizontal(id="folder-picker-recent"):
                    for index, folder in enumerate(self.recent_folders):
                        yield Button(
                            folder.name or folder.as_posix(),
                            id=f"folder-recent-{index}",
                            variant="primary",
                        )
            yield FolderOnlyDirectoryTree(str(self.start_path), id="folder-picker-tree")
            with Horizontal(id="folder-picker-actions"):
                yield Button("Open", id="folder-picker-open", variant="success")
                yield Button("Cancel", id="folder-picker-cancel", variant="warning")

    def on_mount(self) -> None:
        self.query_one("#folder-picker-tree", FolderOnlyDirectoryTree).focus()

    @on(DirectoryTree.DirectorySelected, "#folder-picker-tree")
    def directory_selected(self, event: DirectoryTree.DirectorySelected) -> None:
        self.selected_path = Path(event.path).resolve()

    @on(Button.Pressed, "#folder-picker-open")
    def open_pressed(self) -> None:
        self.dismiss(self.selected_path)

    @on(Button.Pressed, "#folder-picker-cancel")
    def cancel_pressed(self) -> None:
        self.dismiss(None)

    @on(Button.Pressed)
    def recent_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id or ""
        if not button_id.startswith("folder-recent-"):
            return

        try:
            index = int(button_id.rsplit("-", 1)[1])
        except (ValueError, IndexError):
            return

        if 0 <= index < len(self.recent_folders):
            self.dismiss(self.recent_folders[index])
