import pandas as pd
from pathlib import Path
from io import BytesIO

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from urllib.parse import quote_plus
import boto3


print("=" * 70)
print("GOOGLE DRIVE - courier_shifts_incentives ingestion")
print("=" * 70)

# Load environment variables
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

# Connect to AWS
session = boto3.Session(
    aws_access_key_id=os.getenv("PERSONAL_AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("PERSONAL_AWS_REGION", "eu-north-1")
)


SERVICE_ACCOUNT_FILE = (
    BASE_DIR / "credentials" / "google_service_account.json"
)

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]


try:
    credentials = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES
    )

    drive = build("drive", "v3", credentials=credentials)

    print("\nSuccessfully connected to Google Drive.")

    # 2. Downloading the Excel file from Google Drive into memory
    FILE_ID = "1rcSkgFmFglG7dFSrIblO6UmJTvwPBsBZ"

    
    request = drive.files().get_media(fileId=FILE_ID)

    excel_buffer = BytesIO()
    downloader = MediaIoBaseDownload(excel_buffer, request)
    
    done = False
    while not done:
        status, done = downloader.next_chunk()

    excel_buffer.seek(0)
    df = pd.read_excel(excel_buffer, engine="openpyxl")
    print(f"Extracted {len(df)} rows | Columns: {list(df.columns)}")

    # 4. Convert DataFrame to Parquet in memory
    parquet_buffer = BytesIO()
    df.to_parquet(
        parquet_buffer,
        index=False,
        engine="pyarrow",
        coerce_timestamps="us",
        allow_truncated_timestamps=True)
    
    parquet_buffer.seek(0)

   # 5. Upload Parquet buffer to S3
    s3_client = session.client("s3")
    bucket_name = "cdebite-data-lake-project"
    run_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    s3_key = f"bronze/google_sheets/courier_shifts_incentives.parquet"
    
    s3_client.upload_fileobj(parquet_buffer, bucket_name, s3_key)
    print(f"Uploaded to s3://{bucket_name}/{s3_key}")

except Exception as error:
       print(f"An error occurred: {error}")
       raise