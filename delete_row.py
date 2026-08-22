from add_new_row import get_spreadsheet_data
from sheets_client import SHEET_NAME, SPREADSHEET_ID, get_sheets_service

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

EXIT_COMMANDS = {"exit", "quit"}


def get_sheet_id(service):
    """Look up the numeric sheetId for SHEET_NAME

    Args:
        service: Authenticated Sheets API service

    Returns:
        int: The sheet's numeric sheetId

    Raises:
        ValueError: If no sheet named SHEET_NAME is found
    """
    spreadsheet = service.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
    for sheet in spreadsheet["sheets"]:
        properties = sheet["properties"]
        if properties["title"] == SHEET_NAME:
            return properties["sheetId"]
    raise ValueError(f"No sheet named {SHEET_NAME!r} found")


def delete_row_from_spreadsheet(row_number):
    """Delete a row from the spreadsheet, shifting rows below it up

    Args:
        row_number (int): Row number to delete (1-indexed, where 1 is the header)
    """
    service = get_sheets_service(SCOPES)
    sheet_id = get_sheet_id(service)

    body = {
        "requests": [
            {
                "deleteDimension": {
                    "range": {
                        "sheetId": sheet_id,
                        "dimension": "ROWS",
                        "startIndex": row_number - 1,
                        "endIndex": row_number,
                    }
                }
            }
        ]
    }

    result = (
        service.spreadsheets()
        .batchUpdate(spreadsheetId=SPREADSHEET_ID, body=body)
        .execute()
    )

    return result


def prompt_for_row_number():
    """Prompt the user for the row number to delete

    Returns:
        int | None: Row number, or None if the user typed "exit" or "quit"
    """
    value = input("Row number to delete (or 'exit' to cancel): ")
    if value.strip().lower() in EXIT_COMMANDS:
        return None
    return int(value)


def confirm(row_number, existing_row):
    """Ask the user to confirm deletion of a specific row

    Args:
        row_number (int): Row number to delete
        existing_row (list): Current values of that row

    Returns:
        bool: True if the user confirmed
    """
    answer = input(f"Delete row {row_number} {existing_row}? [y/N]: ")
    return answer.strip().lower() == "y"


def main():
    all_rows, _ = get_spreadsheet_data()

    row_number = prompt_for_row_number()
    if row_number is None:
        print("Cancelled. No row deleted.")
        return

    existing_row = all_rows[row_number - 1] if row_number - 1 < len(all_rows) else []
    if not confirm(row_number, existing_row):
        print("Cancelled. No row deleted.")
        return

    delete_row_from_spreadsheet(row_number)
    print(f"Deleted row {row_number}")


if __name__ == "__main__":
    main()
