
import os
from pathlib import Path
import boto3
from dotenv import load_dotenv

# Locate project root and load environment variables
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# Source AWS session (Bootcamp account)
source_session = boto3.Session(
    aws_access_key_id=os.getenv("SOURCE_AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("SOURCE_AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("SOURCE_AWS_REGION")
)

# Destination AWS session (Personal account)
destination_session = boto3.Session(
    aws_access_key_id=os.getenv("PERSONAL_AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("PERSONAL_AWS_REGION")
)

# Verify source AWS identity
source_sts = source_session.client("sts")
source_identity = source_sts.get_caller_identity()

print("SOURCE AWS ACCOUNT")
print("Account:", source_identity["Account"])
print("IAM Identity:", source_identity["Arn"])

print("\nDESTINATION AWS ACCOUNT")

# Verify destination AWS identity
destination_sts = destination_session.client("sts")
destination_identity = destination_sts.get_caller_identity()

print("Account:", destination_identity["Account"])
print("IAM Identity:", destination_identity["Arn"])


       # Connect to source S3
source_s3 = source_session.client("s3")

    # Source bucket
SOURCE_BUCKET = "cde-capstone-project"


# Inspect all Parquet files in both datasets

datasets = {
    "app_events": "cdebite/app_events/",
    "driver_gps_pings": "cdebite/driver_gps_pings/"
}

for dataset_name, prefix in datasets.items():

    paginator = source_s3.get_paginator("list_objects_v2")

 
    total_files = 0
    total_size = 0

    print(f"\n{'=' * 55}")
    print(f"DATASET: {dataset_name}")
    print(f"{'=' * 55}")

    for page in paginator.paginate(
        Bucket=SOURCE_BUCKET,
        Prefix=prefix
    ):
        for obj in page.get("Contents", []):

            if obj["Key"].endswith(".parquet"):
                total_files += 1
                total_size += obj["Size"]

    print("Total Parquet files:", total_files)
    print("Total size (bytes):", total_size)
    print("Total size (MB):", round(total_size / (1024 * 1024), 2))

# Verify destination S3 bucket access

destination_s3 = destination_session.client("s3")

DESTINATION_BUCKET = "cdebite-data-lake-project"

response = destination_s3.head_bucket(
    Bucket=DESTINATION_BUCKET
)

print("\nDESTINATION BUCKET")
print("Bucket:", DESTINATION_BUCKET)
print("Destination bucket is accessible.")