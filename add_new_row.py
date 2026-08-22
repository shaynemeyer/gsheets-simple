from sheets_client import SHEET_NAME, SPREADSHEET_ID, get_sheets_service

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


def get_spreadsheet_data():
    """Fetch spreadsheet data using service account"""
    service = get_sheets_service(SCOPES)

    all_rows = (
        service.spreadsheets()
        .values()
        .get(spreadsheetId=SPREADSHEET_ID, range=SHEET_NAME)
        .execute()["values"]
    )

    headers = all_rows[0]
    return all_rows, headers


def add_row_to_spreadsheet(row_data):
    """Add a new row to the spreadsheet

    Args:
        row_data (list): List of values to add as a new row
    """
    service = get_sheets_service(SCOPES)

    body = {"values": [row_data]}

    result = (
        service.spreadsheets()
        .values()
        .append(
            spreadsheetId=SPREADSHEET_ID,
            range=SHEET_NAME,
            valueInputOption="RAW",
            body=body,
        )
        .execute()
    )

    return result


EXIT_COMMANDS = {"exit", "quit"}


def prompt_for_row(headers):
    """Prompt the user for a value for each column header

    Args:
        headers (list): Column headers to prompt for

    Returns:
        list | None: User-entered values in header order, or None if the
            user typed "exit" or "quit"
    """
    row_data = []
    for header in headers:
        value = input(f"{header} (or 'exit' to cancel): ")
        if value.strip().lower() in EXIT_COMMANDS:
            return None
        row_data.append(value)
    return row_data


def main():
    _, headers = get_spreadsheet_data()
    row_data = prompt_for_row(headers)
    if row_data is None:
        print("Cancelled. No row added.")
        return
    result = add_row_to_spreadsheet(row_data)
    print("Result", result)


if __name__ == "__main__":
    main()
