import boto3
from dotenv import load_dotenv
import pyarrow.parquet as pq
from io import BytesIO

# Load AWS credentials from .env
load_dotenv()

# Connect to Amazon S3
s3 = boto3.client("s3")

# Define bucket
bucket_name = "cde-capstone-project"


# SECTION 1: S3 FOLDER DISCOVERY AND FILE SIZE PROFILING

top_response = s3.list_objects_v2(
    Bucket=bucket_name,
    Delimiter="/"
)

for top in top_response.get("CommonPrefixes", []):
    parent_folder = top["Prefix"]
    print(f"\n|--- Parent: {parent_folder}")

    sub_response = s3.list_objects_v2(
        Bucket=bucket_name,
        Prefix=parent_folder,
        Delimiter="/"
    )

    for sub in sub_response.get("CommonPrefixes", []):
        subfolder = sub["Prefix"]
        print(f"|------ Subfolder: {subfolder}")

        # List files recursively under the dataset prefix
        files_response = s3.list_objects_v2(
            Bucket=bucket_name,
            Prefix=subfolder
        )

        total_size = 0
        file_count = 0

        for obj in files_response.get("Contents", []):
            file_key = obj["Key"]
            file_size = obj["Size"]

            if not file_key.endswith("/"):
                total_size += file_size
                file_count += 1

                file_size_mb = file_size / (1024 * 1024)

                print(
                    f" ==> {file_key} | "
                    f"Size: {file_size_mb:.2f} MB"
                )

        total_size_mb = total_size / (1024 * 1024)

        print(f"Total files: {file_count}")
        print(f"Total dataset size: {total_size_mb:.2f} MB")



# SECTION 2: PARQUET SCHEMA AND DATA INSPECTION


datasets = {
    "APP EVENTS": (
        "cdebite/app_events/year=2026/month=10/day=01/"
        "part-000.snappy.parquet"
    ),
    "DRIVER GPS PINGS": (
        "cdebite/driver_gps_pings/year=2026/month=10/day=01/"
        "part-000.snappy.parquet"
    )
}


for dataset_name, file_key in datasets.items():

    print("\n" + "=" * 65)
    print(f"DATASET: {dataset_name}")
    print("=" * 65)

    # Retrieve Parquet file from S3
    response = s3.get_object(
        Bucket=bucket_name,
        Key=file_key
    )

    # Read binary file content
    file_content = response["Body"].read()

    # Convert bytes into an in-memory file
    parquet_file = BytesIO(file_content)

    # Read Parquet metadata
    parquet_metadata = pq.read_metadata(parquet_file)

    # Read schema
    schema = parquet_metadata.schema.to_arrow_schema()

    # Display column information
    print("\n1. COLUMN NAMES AND DATA TYPES")

    for field in schema:
        print(f"Column: {field.name} | Data type: {field.type}")

    print(f"\nTotal columns: {len(schema)}")

    # Display file metadata
    print("\n2. PARQUET FILE METADATA")
    print(f"Number of rows: {parquet_metadata.num_rows}")
    print(f"Number of row groups: {parquet_metadata.num_row_groups}")
    print(f"Number of columns: {parquet_metadata.num_columns}")

    # Read sample records
    print("\n3. SAMPLE RECORDS")

    parquet_file.seek(0)
    table = pq.read_table(parquet_file)

    sample_df = table.slice(0, 5).to_pandas()

    print(sample_df.to_string(index=False))

    print("\n" + "=" * 65)
