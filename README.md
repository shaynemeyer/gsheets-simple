# gsheets-simple

Small scripts and a terminal UI for reading, adding, editing, and deleting
rows in a Google Sheet via a service account.

## Setup

1. Create a Google Cloud service account with access to the Sheets API, and
   share your spreadsheet with its email address.
2. Copy `.env.example` to `.env` and fill in:
   - `SERVICE_ACCOUNT_FILE` — path to the service account JSON key
   - `SPREADSHEET_ID` — the sheet's ID from its URL
   - `SHEET_NAME` — the tab name to read/write
3. Install dependencies:

   ```sh
   uv sync
   ```

## CLI scripts

- `uv run view_rows.py` — print all rows
- `uv run add_new_row.py` — prompt for a value per column and append a row
- `uv run edit_row.py` — prompt for a row number, then a new value per column
- `uv run edit_cell.py` — prompt for a row, column letter, and value
- `uv run delete_row.py` — prompt for a row number, then confirm before deleting

Each prompt accepts `exit` or `quit` to cancel without writing.

## Terminal UI

```sh
uv run tui.py
```

Shows the sheet in a table, with keys to add, edit, or delete a row.

| Screen | |
| --- | --- |
| Splash (shown while the sheet loads) | ![Splash screen](screenshots/splash.png) |
| Rows table | ![Rows table](screenshots/rows.png) |
| Add row | ![Add row form](screenshots/add_row.png) |
| Edit row | ![Edit row form](screenshots/edit_row.png) |
| Delete row (confirmation required) | ![Delete row confirmation](screenshots/delete_row.png) |

**Keys:** `a` add row, `e` edit selected row, `d` delete selected row (asks
for confirmation), `esc` cancel a form or dialog, `q` quit.
