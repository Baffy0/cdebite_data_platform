import boto3
import os
from dotenv import load_dotenv

#load variable environment
load_dotenv()

#Destination Bucket 
BUCKET_NAME = 'cdebite-data-lake-project'

# AWS region
AWS_REGION = os.getenv("PERSONAL_AWS_REGION", "eu-north-1")


# AWS credentials
session = boto3.Session(
    aws_access_key_id=os.getenv("PERSONAL_AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY"),
    region_name=AWS_REGION
)

s3 = session.client("s3")


# Bronze layer prefixes
prefixes = [
    "bronze/supabase/",
    "bronze/source_s3/",
    "bronze/google_sheets/"
]

# Create the prefixes
for prefix in prefixes:
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=prefix,
        Body=b""
    )
    print(f"Created: s3://{BUCKET_NAME}/{prefix}")

print("\nBronze layer structure created successfully!")