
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


def create_ecr_repository():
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
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )

    try:
        response = ecr.create_repository(
            repositoryName=REPOSITORY_NAME,
            imageScanningConfiguration={
                "scanOnPush": True
            },
            imageTagMutability="MUTABLE"
        )

        repository_uri = response["repository"]["repositoryUri"]

        print("ECR repository created successfully.")
        print("Repository:", repository_uri)

    except ecr.exceptions.RepositoryAlreadyExistsException:
        print(f"Repository '{REPOSITORY_NAME}' already exists.")

    except ClientError as error:
        print("AWS operation failed:", error)
        raise


if __name__ == "__main__":
    create_ecr_repository()
