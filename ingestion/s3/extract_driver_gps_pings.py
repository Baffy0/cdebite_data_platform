import os
from pathlib import Path
from datetime import datetime, timezone

import boto3
from dotenv import load_dotenv

#Locate the root and enviroment variables

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

#Source AWS session
source_session= boto3.Session(
    aws_access_key_id=os.getenv("SOURCE_AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("SOURCE_AWS_SECRET_ACCESS_KEY"),
        region_name=os.getenv("SOURCE_AWS_REGION")
)

#Destination AWS session
destination_session = boto3.Session(
    aws_access_key_id=os.getenv("PERSONAL_AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("PERSONAL_AWS_REGION")
)

#Create s3 clients
source_s3 = source_session.client("s3")
destination_s3 = destination_session.client("s3")

#Define buckets
SOURCE_BUCKET = "cde-capstone-project"
DESTINATION_BUCKET = "cdebite-data-lake-project"

#source and destination prefixes
SOURCE_PREFIX = "cdebite/app_events/"
DESTINATION_PREFIX = "bronze/source_s3/driver_gps_pings/"

print("App Events AWS connections configured.")

#List all driver gps files in source bucket

paginator = source_s3.get_paginator("list_objects_v2")

source_files = []

for page in paginator.paginate(
    Bucket = SOURCE_BUCKET,
    Prefix=SOURCE_PREFIX
):
    for obj in page.get("Contents",[]):

        if obj["Key"].endswith(".parquet"):
            source_files.append(obj)

print("\n APP EVENT SOURCE INVENTORY")
print("Total Parquet files found:", len(source_files))


# Extract dates and generate destination object
transfer_files = []

for obj in source_files:
     
    source_key = obj["Key"]

    #Extract year,month,day from the source path
    path_parts = source_key.split("/")

    year = path_parts[-4].replace("year=", "")
    month = path_parts[-3].replace("month=", "")
    day = path_parts[-2].replace("day=", "")

    #Constract the new filename
    filename = f"drive_gps_pings_{year}-{month}-{day}.parquet"

    #construct destination s3 key
    destination_key = f"{DESTINATION_PREFIX}{filename}"

    transfer_files.append({
          "source_key":source_key,
          "destination_key": destination_key,
          "size": obj["Size"]
    })

    #Display generated filenames
    print("\n GENERATED DESTINATION FILENAMES")

    for file in transfer_files:
        print(file["destination_key"])

    print("\nTotal files prepared:", len(transfer_files))

    print("\nSTARTING APP EVENTS TRANSFER")

    for file in transfer_files:
        source_key = file["source_key"]
        destination_key = file["destination_key"]

        source_response = source_s3.get_object(
            Bucket=SOURCE_BUCKET,
            Key=source_key
        )

        destination_s3.upload_fileobj(
            source_response["Body"],
            DESTINATION_BUCKET,
            destination_key
        )

        print("Transferred:", destination_key)