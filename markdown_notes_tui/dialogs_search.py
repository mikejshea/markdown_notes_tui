from __future__ import annotations

from pathlib import Path
from typing import Optional

from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, OptionList


class GlobalSearchPrompt(ModalScreen[Optional[tuple[str, int, int]]]):
    DEFAULT_CSS = """
    GlobalSearchPrompt {
        align: center middle;
        background: $background 60%;
    }

    #search-dialog {
        width: 95%;
        height: 85%;
        border: solid $primary;
        background: $panel;
        padding: 1;
        layout: vertical;
    }

    #search-title {
        height: 1;
        color: $text;
        text-style: bold;
    }

    #search-query {
        margin-top: 1;
        border: round $primary;
        background: $surface;
        color: $text;
    }

    #search-results {
        height: 1fr;
        margin-top: 1;
        border: round $primary;
        background: $surface;
        color: $text;
    }

    #search-status {
        height: 1;
        color: $text-muted;
        margin-top: 1;
    }

    #search-actions {
        margin-top: 1;
        align: right middle;
    }

    #search-actions Button {
        margin-left: 1;
    }
    """

    MAX_RESULTS = 200

    def __init__(self, root_folder: Path) -> None:
        super().__init__()
        self.root_folder = root_folder.resolve()
        self.matches: list[tuple[Path, int, int, str]] = []

    def compose(self) -> ComposeResult:
        with Vertical(id="search-dialog"):
            yield Label(f"Global Search in {self.root_folder}", id="search-title")
            yield Input(placeholder="Type search text and press Enter", id="search-query")
            yield OptionList(id="search-results")
            yield Label("Enter a query to search .md files", id="search-status")
            with Horizontal(id="search-actions"):
                yield Button("Search", id="search-run", variant="primary")
                yield Button("Open", id="search-open", variant="success")
                yield Button("Cancel", id="search-cancel", variant="warning")

    def on_mount(self) -> None:
        self.query_one("#search-query", Input).focus()

    def _is_hidden_relative(self, path: Path) -> bool:
        try:
            relative = path.relative_to(self.root_folder)
        except ValueError:
            return False
        return any(part.startswith(".") for part in relative.parts)

    def _trim_snippet(self, text: str, max_length: int = 80) -> str:
        cleaned = " ".join(text.strip().split())
        if len(cleaned) <= max_length:
            return cleaned
        return f"{cleaned[: max_length - 1]}…"

    def _run_search(self, query: str) -> None:
        query = query.strip()
        results = self.query_one("#search-results", OptionList)
        status = self.query_one("#search-status", Label)
        self.matches = []

        if not query:
            results.clear_options()
            status.update("Enter a query to search .md files")
            return

        needle = query.casefold()
        count_files = 0

        for path in sorted(self.root_folder.rglob("*.md")):
            if not path.is_file() or self._is_hidden_relative(path):
                continue

            count_files += 1
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            for line_number, line in enumerate(content.splitlines(), start=1):
                column = line.casefold().find(needle)
                if column < 0:
                    continue

                snippet = self._trim_snippet(line)
                self.matches.append((path, line_number, column + 1, snippet))
                if len(self.matches) >= self.MAX_RESULTS:
                    break

            if len(self.matches) >= self.MAX_RESULTS:
                break

        option_labels = []
        for path, line_number, _column, snippet in self.matches:
            try:
                relative = path.relative_to(self.root_folder).as_posix()
            except ValueError:
                relative = path.as_posix()
            option_labels.append(f"• {relative}:{line_number}  {snippet}")

        results.clear_options()
        if option_labels:
            results.add_options(option_labels)
            status.update(f"{len(self.matches)} result(s) across {count_files} file(s)")
        else:
            status.update(f"No results in {count_files} file(s)")

    def _dismiss_selected_match(self) -> None:
        results = self.query_one("#search-results", OptionList)
        highlighted = results.highlighted
        if highlighted is None or highlighted < 0 or highlighted >= len(self.matches):
            return

        path, line_number, column, _ = self.matches[highlighted]
        self.dismiss((str(path), line_number, column))

    @on(Input.Submitted, "#search-query")
    def query_submitted(self, event: Input.Submitted) -> None:
        self._run_search(event.value)

    @on(Button.Pressed, "#search-run")
    def run_pressed(self) -> None:
        query = self.query_one("#search-query", Input).value
        self._run_search(query)

    @on(Button.Pressed, "#search-open")
    def open_pressed(self) -> None:
        self._dismiss_selected_match()

    @on(OptionList.OptionSelected, "#search-results")
    def result_selected(self) -> None:
        self._dismiss_selected_match()

    @on(Button.Pressed, "#search-cancel")
    def cancel_pressed(self) -> None:
        self.dismiss(None)
