
import pandas as pd
from pathlib import Path
from io import BytesIO

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

print("=" * 70)
print("GOOGLE DRIVE - COMPLETE SPREADSHEET DISCOVERY")
print("=" * 70)

BASE_DIR = Path(__file__).resolve().parents[2]

SERVICE_ACCOUNT_FILE = (
    BASE_DIR / "credentials" / "google_service_account.json"
)

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]

# Spreadsheet file types we want to process
SPREADSHEET_TYPES = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "excel",
    "application/vnd.ms-excel": "excel",
    "application/vnd.google-apps.spreadsheet": "google_sheets",
    "text/csv": "csv"
}

try:
    credentials = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES
    )

    drive = build("drive", "v3", credentials=credentials)

    print("\nSuccessfully connected to Google Drive.")

    # Discover all accessible Drive files
    all_files = []
    page_token = None

    while True:
        response = drive.files().list(
            q="trashed = false",
            pageSize=1000,
            pageToken=page_token,
            fields="nextPageToken, files(id, name, mimeType, size)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
            corpora="allDrives"
        ).execute()

        all_files.extend(response.get("files", []))

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    print("\nTOTAL ACCESSIBLE DRIVE FILES:", len(all_files))

    # Identify spreadsheet files
    spreadsheet_files = [
        file for file in all_files
        if file.get("mimeType") in SPREADSHEET_TYPES
    ]

    print("SPREADSHEETS FOUND:", len(spreadsheet_files))

    if not spreadsheet_files:
        print("\nNo accessible spreadsheet files found.")

    # Process every spreadsheet
    for file_number, file_info in enumerate(spreadsheet_files, start=1):

        file_id = file_info["id"]
        file_name = file_info["name"]
        mime_type = file_info["mimeType"]
        file_type = SPREADSHEET_TYPES[mime_type]

        print("\n" + "=" * 70)
        print(f"FILE {file_number}: {file_name}")
        print("=" * 70)

        print("File ID:", file_id)
        print("File type:", file_type)

        try:
            # Download Excel and CSV files.
            # Export native Google Sheets as Excel format.
            if file_type == "google_sheets":
                content = drive.files().export(
                    fileId=file_id,
                    mimeType=(
                        "application/vnd.openxmlformats-officedocument."
                        "spreadsheetml.sheet"
                    )
                ).execute()
            else:
                content = drive.files().get_media(
                    fileId=file_id
                ).execute()

            # Read the workbook or CSV
            if file_type == "csv":
                worksheets = {
                    file_name: pd.read_csv(BytesIO(content))
                }
            else:
                excel_file = pd.ExcelFile(BytesIO(content))
                worksheets = {
                    sheet_name: pd.read_excel(
                        excel_file,
                        sheet_name=sheet_name
                    )
                    for sheet_name in excel_file.sheet_names
                }

            # Profile every worksheet
            for sheet_name, df in worksheets.items():

                print("\nWORKSHEET:", sheet_name)
                print("-" * 50)

                print("Rows:", len(df))
                print("Columns:", len(df.columns))
                print("Column names:", list(df.columns))

                print("\nMissing values:")
                print(df.isnull().sum().to_string())

                print("\nDuplicate rows:", df.duplicated().sum())

                print("\nFirst 5 records:")
                print(df.head().to_string(index=False))

        except Exception as error:
            print("Could not process this file:", error)

    print("\n" + "=" * 70)
    print("GOOGLE DRIVE DISCOVERY COMPLETED")
    print("=" * 70)

except Exception as error:
    print("\nGOOGLE DRIVE DISCOVERY FAILED")
    print("Error:", error)
