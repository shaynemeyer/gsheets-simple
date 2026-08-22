import os

from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build

load_dotenv()

SERVICE_ACCOUNT_FILE = os.getenv("SERVICE_ACCOUNT_FILE")
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
SHEET_NAME = os.getenv("SHEET_NAME")


def get_sheets_service(scopes):
    """Build an authenticated Sheets API service using the service account

    Args:
        scopes (list): OAuth scopes to request

    Returns:
        googleapiclient.discovery.Resource: Authenticated Sheets service
    """
    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=scopes
    )

    return build("sheets", "v4", credentials=credentials)
