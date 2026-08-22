from typing import ClassVar

from textual import work
from textual.app import App, ComposeResult
from textual.binding import BindingType
from textual.containers import Vertical
from textual.screen import ModalScreen, Screen
from textual.widgets import Button, DataTable, Footer, Header, Input, Label, LoadingIndicator

from add_new_row import add_row_to_spreadsheet, get_spreadsheet_data
from delete_row import delete_row_from_spreadsheet
from edit_row import edit_row_in_spreadsheet


class SplashScreen(Screen):
    """Shown briefly on startup while the spreadsheet loads"""

    def compose(self) -> ComposeResult:
        with Vertical(id="splash"):
            yield Label("gsheets-simple", id="splash-title")
            yield LoadingIndicator()


class RowsScreen(Screen):
    """Shows the spreadsheet rows in a table, with actions to add, edit, or delete a row"""

    BINDINGS: ClassVar[list[BindingType]] = [
        ("a", "add_row", "Add row"),
        ("e", "edit_row", "Edit row"),
        ("d", "delete_row", "Delete row"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield DataTable(id="rows-table")
        yield Footer()

    def on_mount(self) -> None:
        self.load_rows()

    def load_rows(self) -> None:
        all_rows, headers = get_spreadsheet_data()
        table = self.query_one(DataTable)
        table.clear(columns=True)
        table.add_columns(*headers)
        table.add_rows(all_rows[1:])

    def action_add_row(self) -> None:
        _, headers = get_spreadsheet_data()
        self.app.push_screen(RowFormScreen(headers), self.on_row_form_result)

    def action_edit_row(self) -> None:
        table = self.query_one(DataTable)
        if table.row_count == 0:
            return

        cursor_row = table.cursor_row
        all_rows, headers = get_spreadsheet_data()
        # +2: skip the header row, and cursor_row is 0-indexed
        row_number = cursor_row + 2
        existing_row = all_rows[cursor_row + 1]

        self.app.push_screen(
            RowFormScreen(headers, values=existing_row, row_number=row_number),
            self.on_row_form_result,
        )

    def on_row_form_result(self, saved: bool) -> None:
        if saved:
            self.load_rows()

    def action_delete_row(self) -> None:
        table = self.query_one(DataTable)
        if table.row_count == 0:
            return

        cursor_row = table.cursor_row
        all_rows, _ = get_spreadsheet_data()
        # +2: skip the header row, and cursor_row is 0-indexed
        row_number = cursor_row + 2
        existing_row = all_rows[cursor_row + 1]

        def on_confirmed(confirmed: bool | None) -> None:
            if confirmed:
                delete_row_from_spreadsheet(row_number)
                self.load_rows()

        self.app.push_screen(ConfirmDeleteScreen(existing_row), on_confirmed)


class ConfirmDeleteScreen(ModalScreen[bool]):
    """Modal asking the user to confirm deleting a row"""

    BINDINGS: ClassVar[list[BindingType]] = [("escape", "cancel", "Cancel")]

    def __init__(self, row_data: list[str]) -> None:
        super().__init__()
        self.row_data = row_data

    def compose(self) -> ComposeResult:
        with Vertical(id="confirm-dialog"):
            yield Label("Delete this row?", id="confirm-title")
            yield Label(", ".join(self.row_data), id="confirm-row")
            yield Button("Delete", id="confirm-delete", variant="error")
            yield Button("Cancel", id="confirm-cancel")

    def on_mount(self) -> None:
        # Default focus on Cancel so pressing Enter doesn't delete by accident
        self.query_one("#confirm-cancel", Button).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "confirm-delete":
            self.dismiss(True)
        else:
            self.action_cancel()

    def action_cancel(self) -> None:
        self.dismiss(False)


class RowFormScreen(Screen):
    """Form for entering or editing a row, one Input per header

    Args:
        headers (list): Column headers to prompt for
        values (list | None): Existing values to pre-fill, or None to add a new row
        row_number (int | None): 1-indexed row number to edit, or None to add a new row
    """

    BINDINGS: ClassVar[list[BindingType]] = [("escape", "cancel", "Cancel")]

    def __init__(
        self,
        headers: list[str],
        values: list[str] | None = None,
        row_number: int | None = None,
    ) -> None:
        super().__init__()
        self.headers = headers
        self.values = values
        self.row_number = row_number

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="form"):
            yield Label("Edit row" if self.row_number else "Add row", id="form-title")
            for i, header in enumerate(self.headers):
                initial = self.values[i] if self.values else ""
                yield Label(header)
                yield Input(value=initial, id=f"field-{i}")
            yield Button("Submit", id="submit", variant="primary")
            yield Button("Cancel", id="cancel")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit":
            self.submit()
        elif event.button.id == "cancel":
            self.action_cancel()

    def submit(self) -> None:
        row_data = [
            self.query_one(f"#field-{i}", Input).value for i in range(len(self.headers))
        ]
        if self.row_number:
            edit_row_in_spreadsheet(self.row_number, row_data)
        else:
            add_row_to_spreadsheet(row_data)
        self.dismiss(True)

    def action_cancel(self) -> None:
        self.dismiss(False)


class SheetsApp(App):
    """A minimal TUI for viewing and adding rows to a Google Sheet"""

    BINDINGS: ClassVar[list[BindingType]] = [("q", "quit", "Quit")]

    CSS = """
    #form {
        padding: 1 2;
        width: 60;
    }

    #splash {
        align: center middle;
        width: 100%;
        height: 100%;
    }

    #splash-title {
        text-style: bold;
        margin-bottom: 1;
    }

    ConfirmDeleteScreen {
        align: center middle;
    }

    #confirm-dialog {
        padding: 1 2;
        width: 60;
        border: thick $error;
    }

    #confirm-row {
        margin-bottom: 1;
        color: $text-muted;
    }
    """

    def on_mount(self) -> None:
        self.push_screen(SplashScreen())
        self.load_and_show_rows()

    @work(thread=True)
    def load_and_show_rows(self) -> None:
        # Pre-fetch so the splash stays up until data is ready, not just mounted
        get_spreadsheet_data()
        self.call_from_thread(self.switch_screen, RowsScreen())


def main() -> None:
    SheetsApp().run()


if __name__ == "__main__":
    main()
