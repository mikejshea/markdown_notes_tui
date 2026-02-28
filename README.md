# Markdown Notes TUI

Small markdown editing app built with [Textual](https://textual.textualize.io/).

## Table of Contents

- [Project layout](#project-layout)
- [Requirements](#requirements)
- [Features](#features)
- [Run](#run)
- [Usage](#usage)
- [Troubleshooting](#troubleshooting)

## Project layout

- `app.py`: lightweight launcher.
- `markdown_notes_tui/app.py`: main Textual application.
- `markdown_notes_tui/dialogs.py`: dialog re-exports for compatibility.
- `markdown_notes_tui/dialogs_basic.py`: name + confirm dialogs.
- `markdown_notes_tui/dialogs_table.py`: table helper dialogs.
- `markdown_notes_tui/dialogs_cheatsheet.py`: cheat sheet dialog.
- `markdown_notes_tui/dialogs_folder.py`: startup folder picker dialog.
- `markdown_notes_tui/dialogs_search.py`: global search dialog.
- `markdown_notes_tui/widgets.py`: custom directory tree widgets.
- `markdown_notes_tui/models.py`: data model(s).
- `markdown_notes_tui/mixins/app_layout.py`: layout, startup folder flow, and status hints.
- `markdown_notes_tui/mixins/document_tabs.py`: tab/document lifecycle.
- `markdown_notes_tui/mixins/editor_input.py`: editor key handling and button dispatch.
- `markdown_notes_tui/mixins/tree_selection.py`: tree selection + status tracking.
- `markdown_notes_tui/mixins/file_actions.py`: new/rename/delete file & folder actions.
- `markdown_notes_tui/mixins/editing_actions.py`: editor change handling and save/cancel/quit actions.
- `markdown_notes_tui/mixins/search_actions.py`: global search actions and result opening.

## Requirements

- Python 3.9+
- Dependencies in `requirements.txt`:
	- `textual`
	- `psutil`
	- `reportlab`

## Features

- Startup folder picker rooted at your home directory.
- Folder picker defaults selection to `~/Documents`.
- Folder picker shows folders only (no files) and hides hidden directories.
- Left pane: folder/file tree rooted at your selected folder.
- Main tree shows directories and `.md` files only.
- Left pane actions: **New File** and **New Folder**.
- Left pane actions: **Rename** and **Delete** for selected tree items.
- Middle pane: tabs for open files and a markdown editor.
- Bottom actions: **Save** and **Cancel**.
- Bottom actions: **Close Tab** and **Quit**.
- Bottom actions: **PDF** exports the current tab to a PDF file.
- Bottom actions: **Insert Table** to scaffold markdown tables.
- Bottom actions: **Cheat Sheet** for quick markdown snippets.
- Right pane: live markdown preview for the active file.
- Top actions: **Distraction Free** hides surrounding UI and shows editor-only mode.
- Top actions: **Search** opens global search.
- Bottom status hints show active root folder, current file size, and cursor line/column.
- Global search (`Ctrl+K`) searches `.md` files under the active root and opens selected matches.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Usage

- On startup, choose the folder to open from a full-size directory picker rooted at your home folder.
- The default selected folder is your `Documents` folder.
- Use **Recent folders** in the startup picker for one-click reopen of previously used roots.
- Recent folders are stored in `~/.markdown_notes_tui_recent_folders.json`.
- The startup picker shows folders only and hides hidden directories.
- Select `.md` files from the left tree to open them.
- Use **New File** / **New Folder** to create content in the selected folder (or file's parent folder).
- New files are automatically created with a `.md` extension.
- Use **Rename** (or `F2`) on a selected file/folder.
- Use **Delete** (or `Shift+Delete`) on a selected file/folder.
- Edit in the middle pane.
- `Ctrl+N` creates a new file, `Ctrl+Shift+N` creates a new folder.
- Click **Save** (or `Ctrl+S`) to write changes to disk.
- Click **Cancel** (or `Ctrl+R`) to revert unsaved edits.
- Click **Close Tab** (or `Ctrl+W`) to close the active editor tab.
- Click **Search** (or press `Ctrl+K`) to open global search, then press Enter to search and Enter on a result to open it.
- Editor shortcuts: `Ctrl+C` copy, `Ctrl+X` cut, `Ctrl+V` paste, `Ctrl+A` select all, `Ctrl+Z` undo, `Ctrl+Y` redo.
- In editor, `Tab` inserts 4 spaces.
- With a line selection in editor, `Tab` indents each selected line by 4 spaces.
- With a line selection in editor, `Shift+Tab` removes up to 4 leading spaces from each selected line.
- With no selection in editor, `Shift+Tab` outdents the current line by up to 4 leading spaces.
- Use `Ctrl+Tab` / `Ctrl+Shift+Tab` to move keyboard focus between editor and buttons.
- Click **PDF** to export the active tab to `<current-file-folder>/<tab-name>.pdf` (overwrites existing file).
- Click **Cheat Sheet** (or `Ctrl+Shift+M`) for sample markdown snippets.
- Click **Distraction Free** (or `Ctrl+Shift+D`) to switch to editor-only mode; press `Ctrl+Shift+D` again to return.
- In some terminals this key may be sent as `Ctrl+D`; `Esc` also exits distraction-free mode.
- `Ctrl+Shift+D` / `Ctrl+D` works from anywhere in the app (tree, buttons, editor, or preview).
- In the cheat sheet: use arrow keys + Enter, click **Insert**, or double-click an item to insert it.
- Click **Insert Table** (or `Ctrl+T`) and choose:
	- **Add blank with number of columns**
	- **Add with column headers** (comma or pipe delimited)
	- **Add full table** (paste CSV or pipe-delimited multiline text)

## Troubleshooting

- `zsh: command not found: python`
	- Use `python3 app.py`, or activate the venv first:
		- `source .venv/bin/activate`
		- `python app.py`
- Missing dependencies (`ModuleNotFoundError` for `textual`, `reportlab`, or `psutil`)
	- Reinstall from requirements:
		- `python3 -m pip install -r requirements.txt`
- PDF export says unavailable
	- `reportlab` is required for PDF export. Install with:
		- `python3 -m pip install reportlab`
- `Ctrl+Shift+D` doesn’t toggle distraction-free mode in your terminal
	- Some terminals send this as `Ctrl+D`; both are supported.
	- `Esc` also exits distraction-free mode.
- Tree doesn’t show expected files
	- The main tree intentionally shows only folders and `.md` files.
	- New files are auto-created with a `.md` extension.
