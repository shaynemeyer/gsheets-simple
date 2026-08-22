from sheets_client import SHEET_NAME, SPREADSHEET_ID, get_sheets_service

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]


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


def main():
    all_rows, _ = get_spreadsheet_data()
    print(all_rows)


if __name__ == "__main__":
    main()
