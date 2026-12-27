
import os
import json
import boto3

from pathlib import Path
from dotenv import load_dotenv
from botocore.exceptions import ClientError


# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load AWS credentials from the project .env file
load_dotenv(PROJECT_ROOT / ".env")

# AWS configuration
AWS_REGION = os.getenv("PERSONAL_AWS_REGION")
AWS_ACCESS_KEY_ID = os.getenv("PERSONAL_AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY")

ROLE_NAME = "GitHubActionsCDEBiteECRRole"

# Create IAM client
iam = boto3.client(
    "iam",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)


def create_github_actions_role():

    trust_policy_path = (
        PROJECT_ROOT / "infrastructure/iam/github_oidc_trust_policy.json"
    )

    with open(trust_policy_path, "r") as file:
        trust_policy = json.load(file)

    try:
        response = iam.create_role(
            RoleName=ROLE_NAME,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description=(
                "Allows GitHub Actions to build and push "
                "CDEBite dbt images to Amazon ECR"
            )
        )

        print("IAM role created successfully.")
        print("Role ARN:", response["Role"]["Arn"])

    except iam.exceptions.EntityAlreadyExistsException:
        print(f"IAM role already exists: {ROLE_NAME}")

    except ClientError as error:
        print("IAM role creation failed:", error)


if __name__ == "__main__":
    create_github_actions_role()
