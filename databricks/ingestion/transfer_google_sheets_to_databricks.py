import os
import boto3
from pathlib import Path
from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient
from io import BytesIO

# this sheet loads google sheets (source) files from the cde s3 bucket to databricks

#connect to s3 bucket
# Project configuration
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")

PERSONAL_AWS_ACCESS_KEY_ID = os.getenv("PERSONAL_AWS_ACCESS_KEY_ID")
PERSONAL_AWS_SECRET_ACCESS_KEY = os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY")
PERSONAL_AWS_REGION = os.getenv("PERSONAL_AWS_REGION")

# AWS S3 source configuration
SOURCE_BUCKET = "cdebite-data-lake-project"
SOURCE_PREFIX = "bronze/google_sheets/"

# Databricks destination configuration
DATABRICKS_HOST = os.getenv("DATABRICKS_SERVER_HOSTNAME")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

VOLUME_PATH = "/Volumes/cdebite_development/bronze/raw_files"

# Connect to AWS S3
s3_client = boto3.client(
    "s3",
    aws_access_key_id= PERSONAL_AWS_ACCESS_KEY_ID,
    aws_secret_access_key= PERSONAL_AWS_SECRET_ACCESS_KEY,
    region_name= PERSONAL_AWS_REGION
)

print("\nSuccessfully Connected to Cdebite S3 bucket....")

# Connect to Databricks
databricks_client = WorkspaceClient(
    host=f"https://{DATABRICKS_HOST.removeprefix('https://')}",
    token=DATABRICKS_TOKEN
)

print("\nSuccessfully Connected to Cdebite Databricks...")

def get_google_sheet_files():

    response = s3_client.list_objects_v2(
        Bucket = SOURCE_BUCKET,
        Prefix =SOURCE_PREFIX
    )

    files = []

    for obj in response.get("Contents",[]):
        if obj["Key"].endswith(".parquet"):
            files.append(obj["Key"])

    return files     


def transfer_google_sheet_file(s3_key):

    # Get the file name from the S3 key
    file_name = Path(s3_key).name

    # Use the file name (without extension) as the folder name
    dataset_name = Path(file_name).stem

    # Create the destination folder in Databricks
    folder_path = f"{VOLUME_PATH}/{dataset_name}"

    databricks_client.files.create_directory(
        directory_path=folder_path
    )

    # Download the file from S3
    response = s3_client.get_object(
        Bucket=SOURCE_BUCKET,
        Key=s3_key
    )

    file_content = response["Body"].read()

    # Define the destination file path
    destination_path = f"{folder_path}/{file_name}"

    # Upload the file to Databricks
    databricks_client.files.upload(
        destination_path,
        BytesIO(file_content),
        overwrite=True
    )

    print(f"Successfully transferred: {file_name}")   


if __name__ == "__main__":

# Get all Google Sheets Parquet files from S3
    google_sheets_files = get_google_sheet_files()

    print(f"Found {len(google_sheets_files)} Google Sheets Parquet files.")

    # Transfer each file to Databricks
    for s3_key in google_sheets_files:
        transfer_google_sheet_file(s3_key)

    print("\nGoogle Sheets transfer completed.")