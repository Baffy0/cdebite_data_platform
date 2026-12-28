import os
import io
from datetime import datetime, timezone
from uuid import UUID
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from urllib.parse import quote_plus
import boto3
import pyarrow.parquet as pq


def convert_uuid_columns(df):
    """
    Convert PostgreSQL UUID values in a DataFrame to strings.
    """
    for column in df.columns:
        if df[column].dtype == "object":
            df[column] = df[column].apply(
                lambda value: str(value) if isinstance(value, UUID) else value
            )
    return df


def main():
    load_dotenv()

    # Connect to AWS
    session = boto3.Session(
        aws_access_key_id=os.getenv("PERSONAL_AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("PERSONAL_AWS_SECRET_ACCESS_KEY"),
        region_name=os.getenv("PERSONAL_AWS_REGION", "eu-north-1")
    )

    s3 = session.client("s3")
    print("Connected to personal AWS S3")

    # Source configuration
    user = os.getenv("SUPABASE_USER")
    password = quote_plus(os.getenv("SUPABASE_PASSWORD", ""))
    host = os.getenv("SUPABASE_HOST")
    port = os.getenv("SUPABASE_PORT", 5432)
    database = os.getenv("SUPABASE_DB")

    db_url = (
        f"postgresql+psycopg2://{user}:{password}"
        f"@{host}:{port}/{database}?sslmode=require"
    )

    try:
        engine = create_engine(db_url)

        with engine.connect() as conn:
            print("Connected to Supabase for restaurants extraction")

            print('=' * 60)
            print('Extraction in progress.....')
            print('=' * 60)

            # Extract restaurants table into DataFrame
            query = "SELECT * FROM cde_capstone_project.restaurants"
            df = pd.read_sql_query(query, conn)

            # Convert PostgreSQL UUID columns to strings
            df = convert_uuid_columns(df)

            # Verify UUID conversion
            remaining_uuids = [
                column for column in df.columns
                if df[column].dtype == "object"
                and df[column].apply(
                    lambda value: isinstance(value, UUID)
                ).any()
            ]

            print(f"UUID columns still remaining: {remaining_uuids}")

            # Get record count and column names
            restaurants_data = len(df)

            print(
                f"Total number of records in restaurants data = "
                f"{restaurants_data}"
            )
            print(f"Columns in this table: {', '.join(df.columns)}")

            print('=' * 60)
            print('Preparing to push to cdebite data lake...')
            print('=' * 60)

            # Convert DataFrame to Parquet in memory
            parquet_buffer = io.BytesIO()

            df.to_parquet(
                parquet_buffer,
                index=False,
                engine="pyarrow",
                coerce_timestamps="us",
                allow_truncated_timestamps=True
            )

            # Verify generated Parquet schema
            parquet_buffer.seek(0)
            parquet_file = pq.ParquetFile(parquet_buffer)

            print("\nGenerated Parquet schema:")
            print(parquet_file.schema)

            # Rewind buffer before uploading
            parquet_buffer.seek(0)

            print("Converted DataFrame to Parquet in memory")

            # S3 destination
            BUCKET_NAME = "cdebite-data-lake-project"

            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

            s3_key = (
                f"bronze/supabase/restaurants/"
                f"restaurants_{timestamp}.parquet"
            )

            # Upload Parquet file to S3
            s3.upload_fileobj(
                parquet_buffer,
                BUCKET_NAME,
                s3_key
            )

            print(f"Successfully uploaded {restaurants_data} records to S3")
            print(f"S3 location: s3://{BUCKET_NAME}/{s3_key}")

    except Exception as error:
        print(
            f"Unable to connect to Supabase for restaurants extraction: "
            f"{error}"
        )
        raise


if __name__ == "__main__":
    main()