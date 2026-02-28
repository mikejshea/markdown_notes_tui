# TODO

## Functionality
- [ ] Add global search across `.md` files in the selected root (filename + content), with Enter to open result.
- [ ] Add quick **Recent Folders** in the startup picker to reopen last-used roots instantly.
- [ ] Add **Autosave** mode (toggle) with interval and dirty-state indicator.
- [ ] Add optional **Open PDF After Export** action.

## Performance / Memory
- [ ] Add a max-open-tabs setting (LRU auto-close least recently used tabs).
- [ ] Add **Large File Mode** (disable live preview + reduce update frequency above a size threshold).
- [ ] Add lightweight file-content cache with cap/eviction to reduce repeated disk reads.

## UX
- [ ] Add command palette (`Ctrl+K`) for all major actions (new file, rename, export PDF, insert table, etc.).
- [ ] Add status bar hints for current file size, line/column, and active root folder.
- [ ] Add split-view presets (editor-only, editor+preview, preview-only).

## Reliability
- [ ] Add a small settings file (JSON/TOML) for persisted preferences (theme, startup folder behavior, autosave, tab limit).
- [ ] Add unit tests for markdown parsing, table insertion, and PDF conversion edge cases.

## Suggested Implementation Pack
- [ ] Build a focused "v1 productivity pack": **Recent Folders + Autosave + Max Open Tabs**.
