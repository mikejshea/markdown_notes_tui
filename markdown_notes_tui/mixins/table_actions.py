from __future__ import annotations

import csv

from textual.widgets import TextArea

from ..dialogs import MultilineTextPrompt, NamePrompt, TableModePrompt


class TableActionsMixin:
    def action_insert_table(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            self._toast("Open a markdown tab before inserting a table", severity="warning")
            return
        self.push_screen(TableModePrompt(), self._handle_table_mode)

    def _handle_table_mode(self, mode: str | None) -> None:
        if mode is None:
            return

        if mode == "blank":
            self.push_screen(
                NamePrompt("How many columns?", "3", action_label="Insert"),
                self._insert_blank_table,
            )
        elif mode == "headers":
            self.push_screen(
                NamePrompt(
                    "Headers (comma or pipe delimited)",
                    "name,email,role",
                    action_label="Insert",
                ),
                self._insert_header_table,
            )
        elif mode == "full":
            self.push_screen(
                MultilineTextPrompt(
                    "Paste CSV or pipe-delimited multiline text (first line is headers)",
                    action_label="Insert",
                ),
                self._insert_full_table,
            )

    def _insert_blank_table(self, value: str | None) -> None:
        if value is None:
            return

        try:
            column_count = int(value.strip())
        except ValueError:
            self._toast("Column count must be a number", severity="error")
            return

        if column_count <= 0:
            self._toast("Column count must be greater than zero", severity="error")
            return

        headers = [f"Column {index + 1}" for index in range(column_count)]
        first_row = [f"value {index + 1}" for index in range(column_count)]
        self._insert_table_markdown(headers, [first_row])

    def _insert_header_table(self, value: str | None) -> None:
        if not value:
            return

        headers = self._parse_single_delimited_line(value)
        if not headers:
            self._toast("Provide at least one header", severity="error")
            return

        first_row = [f"value {index + 1}" for index in range(len(headers))]
        self._insert_table_markdown(headers, [first_row])

    def _insert_full_table(self, value: str | None) -> None:
        if not value:
            return

        rows = self._parse_multiline_data(value)
        if len(rows) < 2:
            self._toast("Provide at least a header row and one data row", severity="error")
            return

        headers = rows[0]
        data_rows = rows[1:]
        self._insert_table_markdown(headers, data_rows)

    def _parse_single_delimited_line(self, text: str) -> list[str]:
        line = text.strip()
        if not line:
            return []

        if "|" in line:
            parts = [part.strip() for part in line.split("|")]
            if len(parts) >= 2 and parts[0] == "" and parts[-1] == "":
                parts = parts[1:-1]
            return [part for part in parts if part]

        reader = csv.reader([line])
        return [cell.strip() for cell in next(reader) if cell.strip()]

    def _parse_multiline_data(self, text: str) -> list[list[str]]:
        raw_lines = [line for line in text.splitlines() if line.strip()]
        if not raw_lines:
            return []

        if "|" in raw_lines[0]:
            rows = [self._parse_single_delimited_line(line) for line in raw_lines]
        else:
            reader = csv.reader(raw_lines)
            rows = [[cell.strip() for cell in row] for row in reader]

        rows = [row for row in rows if row]
        if not rows:
            return []

        header_length = len(rows[0])
        normalized_rows: list[list[str]] = []
        for row in rows:
            if len(row) < header_length:
                row = row + [""] * (header_length - len(row))
            elif len(row) > header_length:
                row = row[:header_length]
            normalized_rows.append(row)

        return normalized_rows

    def _insert_table_markdown(self, headers: list[str], rows: list[list[str]]) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            self._toast("Open a markdown tab before inserting a table", severity="warning")
            return

        table = self._build_table(headers, rows)
        editor = self.query_one("#editor", TextArea)
        snippet = f"\n\n{table}\n\n"

        cursor_row, cursor_column = editor.cursor_location
        current_line = editor.get_line(cursor_row).plain

        if current_line.strip() and cursor_column < len(current_line):
            line_end = editor.get_cursor_line_end_location()
            editor.insert(snippet, location=line_end)
        else:
            editor.insert(snippet)

        self.handle_editor_changed()
        self._toast("Inserted markdown table")

    def _build_table(self, headers: list[str], rows: list[list[str]]) -> str:
        escaped_headers = [self._escape_cell(cell) for cell in headers]
        separator = ["---"] * len(escaped_headers)

        lines = [
            f"| {' | '.join(escaped_headers)} |",
            f"| {' | '.join(separator)} |",
        ]

        for row in rows:
            escaped_row = [self._escape_cell(cell) for cell in row]
            lines.append(f"| {' | '.join(escaped_row)} |")

        return "\n".join(lines)

    def _escape_cell(self, value: str) -> str:
        return value.replace("|", "\\|").strip() or " "
