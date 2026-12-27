
import os
import json

import boto3

from pathlib import Path
from dotenv import load_dotenv
from botocore.exceptions import ClientError


# Locate project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load AWS credentials
load_dotenv(PROJECT_ROOT / ".env")

# AWS configuration
AWS_REGION = os.getenv("PERSONAL_AWS_REGION")
AWS_ACCESS_KEY_ID = os.getenv("PERSONAL_AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY")

ROLE_NAME = "GitHubActionsCDEBiteECRRole"
POLICY_NAME = "CDEBiteECRPushPolicy"


# Create IAM client
iam = boto3.client(
    "iam",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)


def attach_ecr_push_policy():

    policy_path = PROJECT_ROOT / "infrastructure/iam/ecr_push_policy.json"

    with open(policy_path, "r") as file:
        policy_document = json.load(file)

    try:
        iam.put_role_policy(
            RoleName=ROLE_NAME,
            PolicyName=POLICY_NAME,
            PolicyDocument=json.dumps(policy_document)
        )

        print("ECR push policy attached successfully.")
        print("Role:", ROLE_NAME)
        print("Policy:", POLICY_NAME)

    except ClientError as error:
        print("Policy attachment failed:", error)


if __name__ == "__main__":
    attach_ecr_push_policy()
