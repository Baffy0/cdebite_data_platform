# CDEBite Unified Data Platform

## 1. Project Overview

CDEBite is an end-to-end data engineering project that integrates data from multiple sources into a unified data platform. It demonstrates data ingestion, cloud storage, data transformation, workflow orchestration, containerisation, infrastructure as code and CI/CD automation.

The platform uses a Medallion Architecture to organise data into Bronze, Silver and Gold layers, producing analytics-ready datasets for downstream reporting and business intelligence.

## 2. Data Sources

The platform integrates three primary data sources:

| Source | Data | Extraction Method |
|---|---|---|
| Supabase PostgreSQL | Users, restaurants, orders, order items, payments and couriers | Python |
| AWS S3 | Application events and driver GPS pings (Parquet) | Python / Boto3 |
| Google Sheets | Courier shifts, marketing campaigns, restaurant contracts and support disputes | Python / Google Drive API |

Extracted datasets are stored in an AWS S3 data lake before being transferred into Databricks for transformation.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| Source Database | PostgreSQL / Supabase |
| Cloud Storage | AWS S3 |
| Data Warehouse | Databricks |
| Data Transformation | dbt |
| Workflow Orchestration | Apache Airflow |
| Containerisation | Docker |
| Container Registry | Amazon ECR |
| Infrastructure as Code | Terraform |
| CI/CD | GitHub Actions |
| Testing | pytest and dbt tests |

## 4. Data Platform Architecture

The platform follows a Medallion Architecture:

- **Bronze:** Raw source data is extracted using Python and stored in AWS S3. Data is subsequently transferred into Databricks for processing.
- **Silver:** dbt creates staging and intermediate models to clean, standardise and transform source datasets.
- **Gold:** dbt builds dimensional models, fact tables and business-oriented marts for analytics and reporting.

The transformation layer contains 36 dbt models:
- 12 staging models.
- 7 intermediate models.
- 17 Gold models.

## 5. Pipeline Orchestration

Apache Airflow orchestrates the end-to-end data pipeline through the `cdebite_data_pipeline` DAG.

The workflow consists of 18 tasks:

1. Pipeline start.
2. Twelve source ingestion tasks.
3. Three data transfer tasks to Databricks.
4. dbt build.
5. Pipeline completion.

The ingestion and transfer processes use BashOperator tasks, while the dbt transformation process runs using a dedicated Docker image.

## 6. Infrastructure and CI/CD

**AWS and Terraform**
- Terraform provisions and manages the S3 data lake infrastructure.
- S3 bucket versioning, encryption and public access restrictions are configured.
- Amazon ECR stores the containerised dbt environment.

**Docker**
- A dedicated Docker image packages the dbt runtime and required dependencies.
- The image is published to Amazon ECR.

**GitHub Actions**
- Automates code validation and testing.
- Runs Python tests.
- Validates the dbt project.
- Builds the Docker image.
- Authenticates with AWS through GitHub OIDC.
- Publishes the image to Amazon ECR.

## 7. Repository Structure

```text
cdebite_data_platform/
│
├── .github/
│   └── workflows/          # GitHub Actions workflows
│
├── dbt_cdebite/            # dbt project and transformation models
│
├── docs/                   # Project documentation
│
├── infrastructure/
│   └── ecr/                # ECR repository management scripts
│
├── ingestion/
│   ├── postgres/           # Supabase extraction scripts
│   ├── s3/                 # S3 source ingestion scripts
│   └── google_sheets/      # Google Sheets extraction scripts
│
├── orchestration/
│   └── dags/               # Airflow DAG definitions
│
├── terraform/              # AWS infrastructure configuration
│
├── tests/                  # Python tests
│
├── Dockerfile              # dbt Docker image
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## 8. Execution Environment

The project uses environment variables to manage database connections, AWS credentials, Google service account access and Databricks authentication.

Sensitive configuration files and credentials are excluded from version control.

The main components can be executed independently:
- Python scripts handle source extraction and ingestion.
- Airflow coordinates the pipeline.
- dbt executes transformations in Databricks.
- Docker provides a consistent dbt execution environment.
- Terraform manages the AWS S3 infrastructure.
- GitHub Actions automates validation and container publishing.

## 9. Testing and Validation

The platform incorporates multiple validation mechanisms:

- Python unit tests using pytest.
- dbt model and data quality tests.
- dbt project compilation and build validation.
- Docker image build validation.
- Terraform plan validation.
- GitHub Actions workflow validation.

These checks help ensure that ingestion scripts, transformation models, infrastructure configuration and container builds operate as expected.

## 10. Conclusion

CDEBite demonstrates the implementation of a modern data engineering platform, integrating multiple data sources with cloud storage, Databricks, dbt and Apache Airflow.

The project also incorporates infrastructure as code, containerisation and automated CI/CD, providing a foundation for scalable and maintainable data engineering workflows.