import os
from pathlib import Path

from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient

# Locate project root
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# Get Databricks credentials
hostname = os.getenv("DATABRICKS_SERVER_HOSTNAME")
token = os.getenv("DATABRICKS_TOKEN")

# Create Databricks connection
workspace = WorkspaceClient(
    host=f"https://{hostname}" if hostname and not hostname.startswith("https://") else hostname,
    token=token
)

# Test connection
user = workspace.current_user.me()

print("Successfully connected to Databricks!")
print("Authenticated user:", user.user_name)