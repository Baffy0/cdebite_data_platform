
import os
import boto3
from dotenv import load_dotenv
from botocore.exceptions import ClientError

# Load AWS credentials from the project .env file
load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("PERSONAL_AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("PERSONAL_AWS_REGION")

REPOSITORY_NAME = "cdebite-dbt"


def check_ecr_images():

    if not all([
        AWS_ACCESS_KEY_ID,
        AWS_SECRET_ACCESS_KEY,
        AWS_REGION
    ]):
        raise ValueError("AWS credentials or region missing from .env")

    ecr = boto3.client(
        "ecr",
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY
    )

    try:
        response = ecr.describe_images(
            repositoryName=REPOSITORY_NAME
        )

        images = response.get("imageDetails", [])

        if not images:
            print("No complete images found in ECR.")
            return

        print(f"Images found in repository: {REPOSITORY_NAME}\n")

        for image in images:
            print("Tags:", image.get("imageTags", []))
            print("Size:", image.get("imageSizeInBytes"), "bytes")
            print("Pushed:", image.get("imagePushedAt"))
            print("-" * 50)

    except ClientError as error:
        print("AWS operation failed:", error)
        raise


if __name__ == "__main__":
    check_ecr_images()
