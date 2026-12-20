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
SOURCE_PREFIX = "bronze/supabase/"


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

# Parquet files in an supabase(source) dataset folder
def get_supabase_files(dataset_name):

    dataset_prefix =f"{SOURCE_PREFIX}{dataset_name}"

    paginator = s3_client.get_paginator("list_objects_v2")

    files = []

    for page in paginator.paginate(
        Bucket=SOURCE_BUCKET,
        Prefix= dataset_prefix
    ):

        for obj in page.get("Contents",[]):
            if obj["Key"].endswith(".parquet"):
                files.append(obj["Key"])


    return files            

def transfer_supabase_file(s3_key):

        # Extract the file name
        file_name = Path(s3_key).name

        # Extract the dataset folder name from the S3 key
        dataset_name = Path(s3_key).parent.name

        # Create the Databricks destination folder
        folder_path = f"{VOLUME_PATH}/{dataset_name}"

        databricks_client.files.create_directory(
            directory_path=folder_path
        )

        # Download the Parquet file from S3
        response = s3_client.get_object(
            Bucket=SOURCE_BUCKET,
            Key=s3_key
        )

        file_content = response["Body"].read()

    # Upload the file to Databricks
        destination_path = f"{folder_path}/{file_name}"

        databricks_client.files.upload(
            destination_path,
            BytesIO(file_content),
            overwrite=True
        )

        print(f"Successfully transferred: {destination_path}")

def transfer_all_supabase_datasets():

    # List all dataset folders under the Supabase prefix
    response = s3_client.list_objects_v2(
        Bucket=SOURCE_BUCKET,
        Prefix=SOURCE_PREFIX,
        Delimiter="/"
    )

    dataset_folders = response.get("CommonPrefixes", [])

    print(f"Found {len(dataset_folders)} Supabase datasets.")

    # Process each dataset folder
    for folder in dataset_folders:

        dataset_name = folder["Prefix"].rstrip("/").split("/")[-1]

        print("\n" + "=" * 50)
        print(f"DATASET: {dataset_name}")
        print("=" * 50)

        # Get all Parquet files for this dataset
        supabase_files = get_supabase_files(dataset_name)

        print(f"Found {len(supabase_files)} Parquet files.")

        # Transfer each file
        for s3_key in supabase_files:
            transfer_supabase_file(s3_key)

if __name__ == "__main__":

    print("\nStarting Supabase S3 to Databricks transfer...")

    transfer_all_supabase_datasets()

    
    print("\n SUPABASE TRANSFER COMPLETED")
    