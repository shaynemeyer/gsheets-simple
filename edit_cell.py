from sheets_client import SHEET_NAME, SPREADSHEET_ID, get_sheets_service

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def edit_cell_in_spreadsheet(row_number, column_letter, value):
    """Edit a specific cell in the spreadsheet

    Args:
        row_number (int): Row number (1-indexed)
        column_letter (str): Column letter (e.g., 'A', 'B', 'C')
        value: Value to set in the cell
    """
    service = get_sheets_service(SCOPES)

    range_name = f"{SHEET_NAME}!{column_letter}{row_number}"

    body = {"values": [[value]]}

    result = (
        service.spreadsheets()
        .values()
        .update(
            spreadsheetId=SPREADSHEET_ID,
            range=range_name,
            valueInputOption="RAW",
            body=body,
        )
        .execute()
    )

    return result


def prompt_for_cell():
    """Prompt the user for a row number, column letter, and value

    Returns:
        tuple | None: (row_number, column_letter, value), or None if the
            user typed "exit" or "quit"
    """
    row_input = input("Row number (or 'exit' to cancel): ")
    if row_input.strip().lower() in {"exit", "quit"}:
        return None

    column_letter = input("Column letter (or 'exit' to cancel): ")
    if column_letter.strip().lower() in {"exit", "quit"}:
        return None

    value = input("New value (or 'exit' to cancel): ")
    if value.strip().lower() in {"exit", "quit"}:
        return None

    return int(row_input), column_letter.strip().upper(), value


def main():
    cell = prompt_for_cell()
    if cell is None:
        print("Cancelled. No cell edited.")
        return
    row_number, column_letter, value = cell
    result = edit_cell_in_spreadsheet(row_number, column_letter, value)
    print("Result", result)


if __name__ == "__main__":
    main()
