
from datetime import datetime, timezone

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.docker.operators.docker import DockerOperator
from docker.types import Mount


class CDEBiteDockerOperator(DockerOperator):
    template_ext = ()

    @staticmethod
    def unpack_environment_variables(env_str: str) -> dict:
        from pathlib import Path

        env_file = Path(env_str)

        if env_file.is_file():
            env_str = env_file.read_text()

        return DockerOperator.unpack_environment_variables(env_str)
# CDEBite project directory inside the Airflow Docker container
PROJECT_DIR = "/opt/airflow/cdebite"


with DAG(
    dag_id="cdebite_data_pipeline",
    description="Orchestrates the CDEBite unified data platform",
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    schedule=None,
    catchup=False,
    tags=["cdebite", "data-engineering"],
) as dag:

    # --------------------------------------------------
    # 1. PIPELINE START
    # --------------------------------------------------

    pipeline_start = BashOperator(
        task_id="pipeline_start",
        bash_command='echo "Starting CDEBite data pipeline."',
        cwd=PROJECT_DIR,
    )

    # --------------------------------------------------
    # 2. POSTGRESQL INGESTION TASKS
    # --------------------------------------------------

    extract_couriers = BashOperator(
        task_id="extract_couriers",
        bash_command="python ingestion/postgres/extract_couriers.py",
        cwd=PROJECT_DIR,
    )

    extract_order_items = BashOperator(
        task_id="extract_order_items",
        bash_command="python ingestion/postgres/extract_order_items.py",
        cwd=PROJECT_DIR,
    )

    extract_orders = BashOperator(
        task_id="extract_orders",
        bash_command="python ingestion/postgres/extract_orders.py",
        cwd=PROJECT_DIR,
    )

    extract_payments = BashOperator(
        task_id="extract_payments",
        bash_command="python ingestion/postgres/extract_payments.py",
        cwd=PROJECT_DIR,
    )

    extract_restaurants = BashOperator(
        task_id="extract_restaurants",
        bash_command="python ingestion/postgres/extract_restaurants.py",
        cwd=PROJECT_DIR,
    )

    extract_users = BashOperator(
        task_id="extract_users",
        bash_command="python ingestion/postgres/extract_user.py",
        cwd=PROJECT_DIR,
    )

    # --------------------------------------------------
    # 3. GOOGLE SHEETS INGESTION TASKS
    # --------------------------------------------------

    extract_courier_shifts = BashOperator(
        task_id="extract_courier_shifts_incentives",
        bash_command="python ingestion/google_sheets/extract_courier_shifts_incentives.py",
        cwd=PROJECT_DIR,
    )

    extract_marketing_campaigns = BashOperator(
        task_id="extract_marketing_campaigns_promos",
        bash_command="python ingestion/google_sheets/extract_marketing_campaigns_promos.py",
        cwd=PROJECT_DIR,
    )

    extract_restaurant_commissions = BashOperator(
        task_id="extract_restaurant_commission_contracts",
        bash_command="python ingestion/google_sheets/extract_restaurant_commission_contracts.py",
        cwd=PROJECT_DIR,
    )

    extract_support_refunds = BashOperator(
        task_id="extract_support_refunds_disputes",
        bash_command="python ingestion/google_sheets/extract_support_refunds_disputes.py",
        cwd=PROJECT_DIR,
    )

    # --------------------------------------------------
    # 4. AWS S3 INGESTION TASKS
    # --------------------------------------------------

    extract_app_events = BashOperator(
        task_id="extract_app_events",
        bash_command="python ingestion/s3/extract_app_events.py",
        cwd=PROJECT_DIR,
    )

    extract_driver_gps = BashOperator(
        task_id="extract_driver_gps_pings",
        bash_command="python ingestion/s3/extract_driver_gps_pings.py",
        cwd=PROJECT_DIR,
    )

    # --------------------------------------------------
    # 5. DATABRICKS TRANSFER TASKS
    # --------------------------------------------------

    transfer_google_sheets = BashOperator(
        task_id="transfer_google_sheets_to_databricks",
        bash_command="python databricks/ingestion/transfer_google_sheets_to_databricks.py",
        cwd=PROJECT_DIR,
    )

    transfer_s3 = BashOperator(
        task_id="transfer_s3_to_databricks",
        bash_command="python databricks/ingestion/transfer_s3_to_databricks.py",
        cwd=PROJECT_DIR,
    )

    transfer_supabase = BashOperator(
        task_id="transfer_supabase_to_databricks",
        bash_command="python databricks/ingestion/transfer_supabase_to_databricks.py",
        cwd=PROJECT_DIR,
    )
    # --------------------------------------------------
    # 6. DBT TRANSFORMATION TASK
    # --------------------------------------------------

    dbt_build = CDEBiteDockerOperator(
        task_id="dbt_build",
        image="059107732301.dkr.ecr.eu-north-1.amazonaws.com/cdebite-dbt:latest",
        command=["dbt", "build"],
        working_dir="/app/dbt_cdebite",
        env_file="/opt/airflow/cdebite/.env",
        mounts=[
            Mount(
                source="/Users/baffy0/.dbt",
                target="/root/.dbt",
                type="bind",
                read_only=True,
            )
        ],
        mount_tmp_dir=False,
        auto_remove="success",
        docker_url="unix://var/run/docker.sock",
    )

     # --------------------------------------------------
    # 7. PIPELINE END
    # --------------------------------------------------

    pipeline_end = BashOperator(
        task_id="pipeline_end",
        bash_command='echo "CDEBite data pipeline completed successfully."',
        cwd=PROJECT_DIR,
    )


    # --------------------------------------------------
    # 8. PIPELINE DEPENDENCIES
    # --------------------------------------------------

    # Collect all 12 source ingestion tasks
    ingestion_tasks = [
        extract_couriers,
        extract_order_items,
        extract_orders,
        extract_payments,
        extract_restaurants,
        extract_users,
        extract_courier_shifts,
        extract_marketing_campaigns,
        extract_restaurant_commissions,
        extract_support_refunds,
        extract_app_events,
        extract_driver_gps,
    ]

    # Start all source ingestion tasks
    pipeline_start >> ingestion_tasks

    # Start each Databricks transfer only after all

    ingestion_tasks >> transfer_google_sheets
    ingestion_tasks >> transfer_s3
    ingestion_tasks >> transfer_supabase

        # Run dbt only after all Databricks transfers succeed
    [
        transfer_google_sheets,
        transfer_s3,
        transfer_supabase,
    ] >> dbt_build

    # Mark the pipeline as complete after dbt succeeds
    dbt_build >> pipeline_end