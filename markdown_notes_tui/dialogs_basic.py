from __future__ import annotations

from typing import Optional

from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label


class NamePrompt(ModalScreen[Optional[str]]):
    DEFAULT_CSS = """
    NamePrompt {
        align: center middle;
    }

    #name-dialog {
        width: 60;
        height: auto;
        border: solid $primary;
        background: $surface;
        padding: 1 2;
        layout: vertical;
    }

    #name-input {
        margin-top: 1;
    }

    #name-actions {
        margin-top: 1;
        align: right middle;
    }

    #name-actions Button {
        margin-left: 1;
    }
    """

    def __init__(self, title: str, placeholder: str, action_label: str = "Create") -> None:
        super().__init__()
        self.title = title
        self.placeholder = placeholder
        self.action_label = action_label

    def compose(self) -> ComposeResult:
        with Vertical(id="name-dialog"):
            yield Label(self.title)
            yield Input(placeholder=self.placeholder, id="name-input")
            with Horizontal(id="name-actions"):
                yield Button(self.action_label, id="name-create", variant="success")
                yield Button("Cancel", id="name-cancel", variant="warning")

    def on_mount(self) -> None:
        self.query_one("#name-input", Input).focus()

    @on(Input.Submitted)
    def submit_input(self, event: Input.Submitted) -> None:
        self.dismiss(event.value.strip() or None)

    @on(Button.Pressed, "#name-create")
    def create_pressed(self) -> None:
        value = self.query_one("#name-input", Input).value.strip()
        self.dismiss(value or None)

    @on(Button.Pressed, "#name-cancel")
    def cancel_pressed(self) -> None:
        self.dismiss(None)


class ConfirmPrompt(ModalScreen[bool]):
    DEFAULT_CSS = """
    ConfirmPrompt {
        align: center middle;
    }

    #confirm-dialog {
        width: 70;
        height: auto;
        border: solid $primary;
        background: $surface;
        padding: 1 2;
        layout: vertical;
    }

    #confirm-actions {
        margin-top: 1;
        align: right middle;
    }

    #confirm-actions Button {
        margin-left: 1;
    }
    """

    def __init__(self, message: str, confirm_label: str = "Delete") -> None:
        super().__init__()
        self.message = message
        self.confirm_label = confirm_label

    def compose(self) -> ComposeResult:
        with Vertical(id="confirm-dialog"):
            yield Label(self.message)
            with Horizontal(id="confirm-actions"):
                yield Button(self.confirm_label, id="confirm-yes", variant="error")
                yield Button("Cancel", id="confirm-no", variant="warning")

    @on(Button.Pressed, "#confirm-yes")
    def confirm_yes(self) -> None:
        self.dismiss(True)

    @on(Button.Pressed, "#confirm-no")
    def confirm_no(self) -> None:
        self.dismiss(False)
