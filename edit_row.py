from add_new_row import get_spreadsheet_data
from sheets_client import SHEET_NAME, SPREADSHEET_ID, get_sheets_service

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def edit_row_in_spreadsheet(row_number, row_data):
    """Edit an existing row in the spreadsheet

    Args:
        row_number (int): Row number to edit (1-indexed, where 1 is the header)
        row_data (list): List of values to replace the row with
    """
    service = get_sheets_service(SCOPES)

    range_name = f"{SHEET_NAME}!A{row_number}:{chr(64 + len(row_data))}{row_number}"

    body = {"values": [row_data]}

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


EXIT_COMMANDS = {"exit", "quit"}


def prompt_for_row_number():
    """Prompt the user for the row number to edit

    Returns:
        int | None: Row number, or None if the user typed "exit" or "quit"
    """
    value = input("Row number to edit (or 'exit' to cancel): ")
    if value.strip().lower() in EXIT_COMMANDS:
        return None
    return int(value)


def prompt_for_row(headers, existing_row):
    """Prompt the user for a new value for each column header

    Args:
        headers (list): Column headers to prompt for
        existing_row (list): Current values, shown as defaults

    Returns:
        list | None: User-entered values in header order, or None if the
            user typed "exit" or "quit"
    """
    row_data = []
    for i, header in enumerate(headers):
        current = existing_row[i] if i < len(existing_row) else ""
        value = input(f"{header} [{current}] (or 'exit' to cancel): ")
        if value.strip().lower() in EXIT_COMMANDS:
            return None
        row_data.append(value if value else current)
    return row_data


def main():
    all_rows, headers = get_spreadsheet_data()

    row_number = prompt_for_row_number()
    if row_number is None:
        print("Cancelled. No row edited.")
        return

    existing_row = all_rows[row_number - 1] if row_number - 1 < len(all_rows) else []
    row_data = prompt_for_row(headers, existing_row)
    if row_data is None:
        print("Cancelled. No row edited.")
        return

    result = edit_row_in_spreadsheet(row_number, row_data)
    print("Result", result)


if __name__ == "__main__":
    main()
