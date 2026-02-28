from __future__ import annotations

import re
from pathlib import Path
from html import escape

from textual.widgets import Markdown, TextArea

from ..dialogs import CheatSheetPrompt

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        ListFlowable,
        ListItem,
        Paragraph,
        Preformatted,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )
except ImportError:  # pragma: no cover
    colors = None
    letter = None
    ParagraphStyle = None
    getSampleStyleSheet = None
    inch = None
    ListFlowable = None
    ListItem = None
    Paragraph = None
    Preformatted = None
    SimpleDocTemplate = None
    Spacer = None
    Table = None
    TableStyle = None


class EditingActionsMixin:
    def handle_editor_changed(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            return

        editor = self.query_one("#editor", TextArea)
        preview = self.query_one("#preview", Markdown)

        doc = self.documents[self.active_key]
        doc.edited_text = editor.text
        preview.update(doc.edited_text)
        self._refresh_active_tab_label()
        self.call_after_refresh(self._sync_preview_with_editor_cursor)

    def handle_editor_selection_changed(self) -> None:
        self._sync_preview_with_editor_cursor()

    def _sync_preview_with_editor_cursor(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            return

        editor = self.query_one("#editor", TextArea)
        preview = self.query_one("#preview", Markdown)

        preview_max_scroll = max(0, preview.virtual_size.height - preview.size.height)
        if preview_max_scroll <= 0:
            return

        editor_max_scroll = max(0, editor.virtual_size.height - editor.size.height)
        if editor_max_scroll > 0:
            ratio = min(1.0, max(0.0, editor.scroll_offset.y / editor_max_scroll))
            target_y = int(ratio * preview_max_scroll)
            preview.scroll_to(y=target_y, animate=False)
            return

        total_lines = max(1, editor.text.count("\n") + 1)
        cursor_row, _ = editor.cursor_location
        line_ratio = 0.0 if total_lines <= 1 else cursor_row / (total_lines - 1)

        target_y = int(line_ratio * preview_max_scroll)
        preview.scroll_to(y=target_y, animate=False)

    def action_save_current(self) -> None:
        self._save_current()

    def action_cancel_current(self) -> None:
        self._cancel_current()

    def action_quit_app(self) -> None:
        self.exit()

    def action_export_pdf(self) -> None:
        self._export_current_pdf()

    def action_open_cheat_sheet(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            self._toast("Open a markdown tab before using cheat sheet", severity="warning")
            return
        self.push_screen(CheatSheetPrompt(), self._insert_cheat_sheet_template)

    def _insert_cheat_sheet_template(self, template: str | None) -> None:
        if not template:
            return
        if self.active_key is None or self.active_key not in self.documents:
            self._toast("Open a markdown tab before using cheat sheet", severity="warning")
            return

        editor = self.query_one("#editor", TextArea)
        location = editor.cursor_location

        if "|" in template:
            before, after = template.split("|", 1)
            if after:
                editor.insert(after, location=location)
            result = editor.insert(before, location=location)
            editor.move_cursor(result.end_location)
        else:
            editor.insert(template, location=location)

        self.handle_editor_changed()
        self._toast("Inserted cheat sheet snippet")

    def _save_current(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            return

        doc = self.documents[self.active_key]
        doc.path.parent.mkdir(parents=True, exist_ok=True)
        doc.path.write_text(doc.edited_text, encoding="utf-8")
        doc.saved_text = doc.edited_text
        self._refresh_active_tab_label()
        self._toast(f"Saved {doc.path.name}")

    def _cancel_current(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            return

        doc = self.documents[self.active_key]
        doc.edited_text = doc.saved_text
        self._activate_document(self.active_key)
        self._refresh_active_tab_label()
        self._toast(f"Reverted {doc.path.name}")

    def _export_current_pdf(self) -> None:
        if self.active_key is None or self.active_key not in self.documents:
            self._toast("No open tab to export", severity="warning")
            return
        if (
            letter is None
            or inch is None
            or SimpleDocTemplate is None
            or Paragraph is None
            or Spacer is None
        ):
            self._toast("PDF export unavailable (install reportlab)", severity="error")
            return

        doc = self.documents[self.active_key]
        output_path = doc.path.with_suffix(".pdf")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        pdf = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            leftMargin=0.75 * inch,
            rightMargin=0.75 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
        )

        story = self._markdown_to_pdf_story(doc.edited_text)
        pdf.build(story)
        self._toast(f"Exported PDF: {output_path.name}")

    def _markdown_to_pdf_story(self, markdown_text: str) -> list:
        styles = getSampleStyleSheet()
        body_style = ParagraphStyle(
            "Body",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=14,
            spaceAfter=6,
        )
        code_style = ParagraphStyle(
            "Code",
            parent=styles["BodyText"],
            fontName="Courier",
            fontSize=9,
            leading=12,
            backColor="#f3f3f3",
            leftIndent=8,
            rightIndent=8,
            spaceAfter=8,
            borderColor="#dddddd",
            borderWidth=0.5,
            borderPadding=6,
        )

        heading_styles = {
            1: ParagraphStyle("H1", parent=styles["Heading1"], fontSize=20, spaceAfter=10),
            2: ParagraphStyle("H2", parent=styles["Heading2"], fontSize=16, spaceAfter=8),
            3: ParagraphStyle("H3", parent=styles["Heading3"], fontSize=13, spaceAfter=7),
            4: ParagraphStyle("H4", parent=styles["Heading4"], fontSize=11, spaceAfter=6),
        }

        lines = markdown_text.splitlines()
        story: list = []
        idx = 0

        while idx < len(lines):
            line = lines[idx]
            stripped = line.strip()

            if stripped.startswith("```"):
                idx += 1
                block_lines: list[str] = []
                while idx < len(lines) and not lines[idx].strip().startswith("```"):
                    block_lines.append(lines[idx])
                    idx += 1
                if idx < len(lines):
                    idx += 1
                story.append(Preformatted("\n".join(block_lines) or " ", code_style))
                continue

            table_rows = self._parse_markdown_table(lines, idx)
            if table_rows is not None:
                table_flowable, consumed = table_rows
                story.append(table_flowable)
                story.append(Spacer(1, 8))
                idx += consumed
                continue

            if not stripped:
                story.append(Spacer(1, 6))
                idx += 1
                continue

            heading_match = re.match(r"^(#{1,6})\s+(.*)$", stripped)
            if heading_match:
                level = min(len(heading_match.group(1)), 4)
                heading_text = self._inline_markdown_to_para_markup(heading_match.group(2).strip())
                story.append(Paragraph(heading_text, heading_styles[level]))
                idx += 1
                continue

            if re.match(r"^\s*[-*+]\s+", line):
                list_items: list = []
                while idx < len(lines) and re.match(r"^\s*[-*+]\s+", lines[idx]):
                    item_text = re.sub(r"^\s*[-*+]\s+", "", lines[idx]).strip()
                    list_items.append(ListItem(Paragraph(self._inline_markdown_to_para_markup(item_text), body_style)))
                    idx += 1
                story.append(ListFlowable(list_items, bulletType="bullet", leftIndent=14))
                story.append(Spacer(1, 6))
                continue

            if re.match(r"^\s*\d+\.\s+", line):
                list_items = []
                while idx < len(lines) and re.match(r"^\s*\d+\.\s+", lines[idx]):
                    item_text = re.sub(r"^\s*\d+\.\s+", "", lines[idx]).strip()
                    list_items.append(ListItem(Paragraph(self._inline_markdown_to_para_markup(item_text), body_style)))
                    idx += 1
                story.append(ListFlowable(list_items, bulletType="1", leftIndent=14))
                story.append(Spacer(1, 6))
                continue

            if stripped.startswith(">"):
                quote_lines: list[str] = []
                while idx < len(lines) and lines[idx].strip().startswith(">"):
                    quote_lines.append(lines[idx].strip().lstrip(">").strip())
                    idx += 1
                quote_style = ParagraphStyle(
                    "Quote",
                    parent=body_style,
                    leftIndent=16,
                    borderColor="#cccccc",
                    borderWidth=0.5,
                    borderPadding=6,
                    textColor="#555555",
                    spaceAfter=8,
                )
                story.append(Paragraph(self._inline_markdown_to_para_markup(" ".join(quote_lines)), quote_style))
                continue

            paragraph_lines = [stripped]
            idx += 1
            while idx < len(lines):
                candidate = lines[idx].strip()
                if (
                    not candidate
                    or candidate.startswith("#")
                    or candidate.startswith("```")
                    or candidate.startswith(">")
                    or re.match(r"^[-*+]\s+", candidate)
                    or re.match(r"^\d+\.\s+", candidate)
                ):
                    break
                paragraph_lines.append(candidate)
                idx += 1

            paragraph_text = " ".join(paragraph_lines)
            story.append(Paragraph(self._inline_markdown_to_para_markup(paragraph_text), body_style))

        if not story:
            story.append(Paragraph(" ", body_style))
        return story

    def _parse_markdown_table(self, lines: list[str], start_idx: int):
        if Table is None or TableStyle is None or colors is None:
            return None

        if start_idx + 1 >= len(lines):
            return None

        header = lines[start_idx].strip()
        separator = lines[start_idx + 1].strip()

        if "|" not in header or "|" not in separator:
            return None

        separator_cells = [cell.strip() for cell in separator.strip("|").split("|")]
        if not separator_cells or not all(re.match(r"^:?-{3,}:?$", cell) for cell in separator_cells):
            return None

        rows: list[list[str]] = [self._split_table_row(header)]
        idx = start_idx + 2
        while idx < len(lines) and "|" in lines[idx]:
            row = lines[idx].strip()
            if not row:
                break
            rows.append(self._split_table_row(row))
            idx += 1

        col_count = len(rows[0]) if rows and rows[0] else 0
        if col_count == 0:
            return None

        normalized_rows: list[list[str]] = []
        for row in rows:
            if len(row) < col_count:
                row = row + [""] * (col_count - len(row))
            elif len(row) > col_count:
                row = row[:col_count]
            normalized_rows.append([cell.strip() for cell in row])

        table = Table(normalized_rows, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ececec")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bbbbbb")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]
            )
        )
        return table, idx - start_idx

    def _split_table_row(self, line: str) -> list[str]:
        text = line.strip()
        if text.startswith("|"):
            text = text[1:]
        if text.endswith("|"):
            text = text[:-1]
        return [cell.strip() for cell in text.split("|")]

    def _inline_markdown_to_para_markup(self, text: str) -> str:
        safe = escape(text)
        safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
        safe = re.sub(r"\*(.+?)\*", r"<i>\1</i>", safe)
        safe = re.sub(r"`(.+?)`", r"<font face='Courier'>\1</font>", safe)
        safe = re.sub(r"\[(.+?)\]\((.+?)\)", r"<a href='\2'>\1</a>", safe)
        return safe
