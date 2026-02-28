from __future__ import annotations

from typing import Optional

from textual import events, on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Markdown, OptionList, TextArea


class CheatSheetPrompt(ModalScreen[Optional[str]]):
    DEFAULT_CSS = """
    CheatSheetPrompt {
        align: center middle;
    }

    #cheat-dialog {
        width: 100%;
        height: 100%;
        border: solid $primary;
        background: $surface;
        padding: 1;
        layout: vertical;
    }

    #cheat-main {
        height: 3fr;
        layout: horizontal;
        margin-top: 1;
    }

    #cheat-options {
        width: 36;
    }

    #cheat-sample {
        width: 1fr;
        margin-left: 1;
    }

    #cheat-render {
        height: 2fr;
        border: solid $primary;
        padding: 0 1;
        overflow-y: auto;
    }

    #cheat-render-label {
        height: 1;
        margin-top: 1;
        color: $text-muted;
    }

    #cheat-actions {
        margin-top: 1;
        align: right middle;
    }

    #cheat-actions Button {
        margin-left: 1;
    }
    """

    ITEMS: list[tuple[str, str, str]] = [
        ("Bold Text", "Bold Text: **sample**", "**|**"),
        ("Italic Text", "Italic Text: *sample*", "*|*"),
        ("Heading", "Heading: ## Section Title", "## |"),
        ("Link", "Link: [Title](https://example.com)", "[|](https://example.com)"),
        ("Inline Code", "Inline code: `value`", "`|`"),
        (
            "Code Block",
            "```python\nprint('hello')\n```",
            "```\n|\n```",
        ),
        ("Checklist", "- [ ] Follow up item", "- [ ] |"),
        (
            "Block Quote",
            "> Important note",
            "> |",
        ),
        (
            "Table",
            "| Name | Role |\n| --- | --- |\n| Mike | Admin |",
            "| Column 1 | Column 2 |\n| --- | --- |\n| | |",
        ),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.current_index = 0

    def compose(self) -> ComposeResult:
        with Vertical(id="cheat-dialog"):
            yield Label("Markdown Cheat Sheet (single-click to preview, double-click or Insert to add)")
            with Horizontal(id="cheat-main"):
                yield OptionList(*(item[0] for item in self.ITEMS), id="cheat-options")
                yield TextArea("", id="cheat-sample")
            yield Label("Rendered Preview", id="cheat-render-label")
            yield Markdown("_Rendered preview will appear here._", id="cheat-render")
            with Horizontal(id="cheat-actions"):
                yield Button("Insert", id="cheat-insert", variant="success")
                yield Button("Cancel", id="cheat-cancel", variant="warning")

    def on_mount(self) -> None:
        sample = self.query_one("#cheat-sample", TextArea)
        rendered = self.query_one("#cheat-render", Markdown)
        sample.read_only = True
        rendered.show_vertical_scrollbar = True
        rendered.show_horizontal_scrollbar = False
        self.current_index = 0
        self.call_after_refresh(self._update_sample)
        self.query_one("#cheat-options", OptionList).focus()

    def _current_index(self) -> int:
        return self.current_index

    def _set_current_index(self, event: object) -> None:
        option_index = getattr(event, "option_index", None)
        if option_index is not None:
            self.current_index = int(option_index)
            return

        options = self.query_one("#cheat-options", OptionList)
        highlighted = options.highlighted
        self.current_index = 0 if highlighted is None else int(highlighted)

    def _current_template(self) -> str:
        return self.ITEMS[self._current_index()][2]

    def _update_sample(self) -> None:
        sample = self.query_one("#cheat-sample", TextArea)
        rendered = self.query_one("#cheat-render", Markdown)
        title, markdown_text, template = self.ITEMS[self._current_index()]
        sample.text = (
            f"{title}\n\n"
            f"Sample markdown:\n{markdown_text}\n\n"
            f"Inserted template:\n{template.replace('|', '')}"
        )
        rendered.update(
            f"{markdown_text}\n\n"
            f"---\n"
            f"_Tip: single-click to preview, double-click or Insert to add._"
        )

    @on(OptionList.OptionHighlighted, "#cheat-options")
    def option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        self._set_current_index(event)
        self._update_sample()

    @on(OptionList.OptionSelected, "#cheat-options")
    def option_selected(self, event: OptionList.OptionSelected) -> None:
        self._set_current_index(event)
        self._update_sample()

    @on(events.Click, "#cheat-options")
    def option_click(self, event: events.Click) -> None:
        if getattr(event, "chain", 1) >= 2:
            self.dismiss(self._current_template())

    @on(Button.Pressed, "#cheat-insert")
    def insert_pressed(self) -> None:
        self.dismiss(self._current_template())

    @on(Button.Pressed, "#cheat-cancel")
    def cancel_pressed(self) -> None:
        self.dismiss(None)
