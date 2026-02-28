from __future__ import annotations

from typing import Optional

from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, TextArea


class TableModePrompt(ModalScreen[Optional[str]]):
    DEFAULT_CSS = """
    TableModePrompt {
        align: center middle;
    }

    #table-mode-dialog {
        width: 64;
        height: auto;
        border: solid $primary;
        background: $surface;
        padding: 1 2;
        layout: vertical;
    }

    #table-mode-actions {
        margin-top: 1;
        layout: vertical;
    }

    #table-mode-actions Button {
        margin-top: 1;
    }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="table-mode-dialog"):
            yield Label("Insert markdown table")
            with Vertical(id="table-mode-actions"):
                yield Button("1) Add blank with number of columns", id="mode-blank")
                yield Button("2) Add with column headers", id="mode-headers")
                yield Button("3) Add full table", id="mode-full")
                yield Button("Cancel", id="mode-cancel", variant="warning")

    @on(Button.Pressed, "#mode-blank")
    def mode_blank(self) -> None:
        self.dismiss("blank")

    @on(Button.Pressed, "#mode-headers")
    def mode_headers(self) -> None:
        self.dismiss("headers")

    @on(Button.Pressed, "#mode-full")
    def mode_full(self) -> None:
        self.dismiss("full")

    @on(Button.Pressed, "#mode-cancel")
    def mode_cancel(self) -> None:
        self.dismiss(None)


class MultilineTextPrompt(ModalScreen[Optional[str]]):
    DEFAULT_CSS = """
    MultilineTextPrompt {
        align: center middle;
    }

    #multiline-dialog {
        width: 90;
        height: 24;
        border: solid $primary;
        background: $surface;
        padding: 1 2;
        layout: vertical;
    }

    #multiline-input {
        height: 1fr;
        margin-top: 1;
    }

    #multiline-actions {
        margin-top: 1;
        align: right middle;
    }

    #multiline-actions Button {
        margin-left: 1;
    }
    """

    def __init__(self, title: str, action_label: str = "Insert") -> None:
        super().__init__()
        self.title = title
        self.action_label = action_label

    def compose(self) -> ComposeResult:
        with Vertical(id="multiline-dialog"):
            yield Label(self.title)
            yield TextArea("", id="multiline-input")
            with Horizontal(id="multiline-actions"):
                yield Button(self.action_label, id="multiline-submit", variant="success")
                yield Button("Cancel", id="multiline-cancel", variant="warning")

    def on_mount(self) -> None:
        self.query_one("#multiline-input", TextArea).focus()

    @on(Button.Pressed, "#multiline-submit")
    def multiline_submit(self) -> None:
        value = self.query_one("#multiline-input", TextArea).text.strip()
        self.dismiss(value or None)

    @on(Button.Pressed, "#multiline-cancel")
    def multiline_cancel(self) -> None:
        self.dismiss(None)
