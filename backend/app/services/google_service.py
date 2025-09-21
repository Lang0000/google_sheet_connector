import gspread
import pandas as pd
import time  # Add import for pauses
from typing import List, Dict, Any, Tuple
from app.core.config import settings

SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets.readonly',
    'https://www.googleapis.com/auth/drive.readonly'
]


class GoogleSheetsService:
    """Service for interacting with the Google Sheets API."""

    def __init__(self):
        self.client = self._get_client()

    def _get_client(self) -> gspread.client.Client:
        credentials_path = str(settings.GOOGLE_CREDENTIALS_PATH)
        try:
            client = gspread.service_account(filename=credentials_path, scopes=SCOPES)
            return client
        except FileNotFoundError:
            raise ConnectionError("Google credentials file not found. Please upload it.")
        except Exception:
            raise ConnectionError("Invalid Google credentials file or configuration.")

    def get_all_spreadsheets(self) -> List[Dict[str, Any]]:
        try:
            spreadsheets = self.client.list_spreadsheet_files()
            return [{"id": sheet['id'], "title": sheet['name']} for sheet in spreadsheets]
        except Exception:
            raise ConnectionError("Could not connect to Google Drive API to list spreadsheets.")

    def get_sheet_details(self, google_sheet_id: str) -> Tuple[str, List[Dict[str, Any]]]:
        try:
            spreadsheet = self.client.open_by_key(google_sheet_id)
            worksheets_details = []
            for worksheet in spreadsheet.worksheets():
                columns = worksheet.row_values(1)
                worksheets_details.append({"id": worksheet.id, "title": worksheet.title, "columns": columns})
            return spreadsheet.title, worksheets_details
        except gspread.exceptions.SpreadsheetNotFound:
            raise FileNotFoundError(f"Spreadsheet not found with ID: {google_sheet_id}")
        except Exception:
            raise ConnectionError(f"Could not retrieve details for sheet {google_sheet_id}.")

    def get_worksheet_data(self, google_sheet_id: str, worksheet_id: int) -> Tuple[str, str, pd.DataFrame]:
        """
        Downloads data from a worksheet with automatic retries on quota exceeded.
        """
        max_retries = 5
        base_delay = 2

        for attempt in range(max_retries):
            try:
                spreadsheet = self.client.open_by_key(google_sheet_id)
                worksheet = spreadsheet.get_worksheet_by_id(worksheet_id)
                data = worksheet.get_all_records(head=1)
                df = pd.DataFrame(data)

                new_columns = []
                for i, col in enumerate(df.columns):
                    if not col or not isinstance(col, str) or col.strip() == "":
                        new_columns.append(f"unnamed_column_{i + 1}")
                    else:
                        new_columns.append(col)
                df.columns = new_columns

                return spreadsheet.title, worksheet.title, df

            except gspread.exceptions.APIError as e:
                if e.response.status_code == 429:
                    if attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        time.sleep(delay)
                    else:
                        raise IOError("Failed to read data due to persistent rate limiting.") from e
                else:
                    raise IOError("An unexpected Google API error occurred.") from e
            except gspread.exceptions.WorksheetNotFound:
                raise IndexError(f"Worksheet with ID {worksheet_id} not found.")
            except Exception as e:
                raise IOError("An unknown error occurred while fetching worksheet data.") from e

        raise IOError("Failed to read data from the specified worksheet after all retries.")