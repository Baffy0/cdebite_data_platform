import os
import boto3
from pathlib import Path
from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient
from io import BytesIO


# Project configuration
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")

PERSONAL_AWS_ACCESS_KEY_ID = os.getenv("PERSONAL_AWS_ACCESS_KEY_ID")
PERSONAL_AWS_SECRET_ACCESS_KEY = os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY")
PERSONAL_AWS_REGION = os.getenv("PERSONAL_AWS_REGION")

# AWS S3 source configuration
SOURCE_BUCKET = "cdebite-data-lake-project"
SOURCE_PREFIX = "bronze/source_s3/"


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


# Parquet files in an S3 dataset folder
def get_s3_files(dataset_name):

    dataset_prefix = f"{SOURCE_PREFIX}{dataset_name}/"

    paginator = s3_client.get_paginator("list_objects_v2")

    files = []

    for page in paginator.paginate(
        Bucket=SOURCE_BUCKET,
        Prefix=dataset_prefix
    ):
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(".parquet"):
                files.append(obj["Key"])

    return files



# Create dataset folders in Databricks
def create_dataset_folder(dataset_name):

    folder_path = f"{VOLUME_PATH}/{dataset_name}"

    databricks_client.files.create_directory(
        directory_path=folder_path
    )

    print(f"Created Databricks folder: {folder_path}")




    # Transfer individual files from S3 to Databricks
def transfer_file(s3_key, dataset_name):

    # Get the original filename
    file_name = Path(s3_key).name

    # Download the file from AWS S3
    response = s3_client.get_object(
        Bucket=SOURCE_BUCKET,
        Key=s3_key
    )

    file_content = response["Body"].read()

    # Prepare the Databricks destination
    destination_path = f"{VOLUME_PATH}/{dataset_name}/{file_name}"

    # Upload the file to Databricks
    databricks_client.files.upload(
        destination_path,
        BytesIO(file_content),
        overwrite=True
    )

    print(f"Transferred: {file_name}")

    # Transfer all files belonging to a dataset
def transfer_dataset(dataset_name):

    print(f"\nStarting transfer for: {dataset_name}")

    # Discover all Parquet files
    s3_files = get_s3_files(dataset_name)

    print(f"Found {len(s3_files)} Parquet files")

    # Create the destination folder
    create_dataset_folder(dataset_name)

    # Transfer each file
    for s3_key in s3_files:
        transfer_file(s3_key, dataset_name)

    print(f"Completed transfer for: {dataset_name}")


if __name__ == "__main__":

    datasets = [
        "app_events",
        "driver_gps_pings"
    ]

    for dataset in datasets:
        transfer_dataset(dataset)

     