# CDEBite Unified Data Platform

## 1. Project Overview

The **CDEBite Unified Data Platform** is an end-to-end data engineering solution designed to integrate data from multiple operational sources into a centralised analytics environment.

The platform ingests, stores, transfers and transforms data from Supabase PostgreSQL, AWS S3 and Google Sheets using Python, AWS, Databricks, dbt and Apache Airflow.

The objective is to establish a reliable and scalable data platform that provides consolidated, analytics-ready datasets for business intelligence and decision-making.

## 2. Data Sources

The platform integrates three primary data sources.

### Supabase PostgreSQL
Six operational datasets:
- Users
- Restaurants
- Orders
- Order Items
- Payments
- Couriers

### AWS S3
Two Parquet datasets:
- App Events
- Driver GPS Pings

### Google Sheets
Four business datasets:
- Courier Shifts and Incentives
- Marketing Campaigns and Promotions
- Restaurant Commission Contracts
- Support Refunds and Disputes

## 3. Platform Architecture

The platform follows a Medallion Architecture with Bronze, Silver and Gold data layers.

### Data Ingestion
Python scripts extract data from the three source systems and store the extracted datasets as Parquet files in AWS S3.

### Bronze Layer
AWS S3 serves as the initial Bronze data lake, with separate prefixes for each source:

- `bronze/supabase/`
- `bronze/source_s3/`
- `bronze/google_sheets/`

Python transfer scripts move the Parquet files into a Databricks Unity Catalog Volume.

The Bronze source tables are registered separately in Databricks using SQL.

### Silver Layer
dbt creates staging and intermediate views in the Silver layer.

- **Staging:** Standardises and cleans source data.
- **Intermediate:** Applies reusable transformations and combines related datasets.

### Gold Layer
dbt creates persisted analytical tables organised into:

- **Dimensions:** Customers, couriers, restaurants and marketing campaigns.
- **Facts:** Orders, payments, order items, app events, GPS pings, refund disputes and restaurant commission contracts.
- **Business Marts:** Customer, courier, restaurant, marketing, payment and revenue performance.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and transfer |
| PostgreSQL / Supabase | Operational data source |
| AWS S3 | Parquet storage and Bronze data lake |
| AWS IAM | Cloud access management |
| AWS ECR | Container image registry (deployment pending) |
| Databricks | Data storage and transformation environment |
| Unity Catalog | Data governance and organisation |
| dbt Core | SQL transformations and data modelling |
| Apache Airflow | Pipeline orchestration |
| Docker | Containerised dbt execution |
| Terraform | Infrastructure as Code |
| Git / GitHub | Version control and project collaboration |

## 5. Data Transformation

The dbt project contains 36 transformation models.

| Layer | Models | Materialisation |
|---|---:|---|
| Staging | 12 | Views |
| Intermediate | 7 | Views |
| Gold | 17 | Tables |
| **Total** | **36** | |

The models are organised under:

```text
dbt_cdebite/
├── models/
│   ├── staging/
│   ├── intermediate/
│   └── gold/
│       ├── dimensions/
│       ├── facts/
│       └── business/
├── macros/
├── tests/
├── dbt_project.yml
└── packages.yml
```

## 6. Pipeline Orchestration

Apache Airflow orchestrates the end-to-end data pipeline through a DAG named:

`cdebite_data_pipeline`

The DAG contains 18 tasks:

| Task Group | Number of Tasks |
|---|---:|
| Pipeline start | 1 |
| Source ingestion | 12 |
| Databricks transfers | 3 |
| dbt build | 1 |
| Pipeline end | 1 |
| **Total** | **18** |

The execution sequence is:

1. Pipeline start.
2. Twelve ingestion tasks execute in parallel.
3. Three Databricks transfer tasks execute after ingestion completes.
4. dbt builds the transformation models after all transfers complete.
5. Pipeline end.

The dbt build runs inside a dedicated Docker image.

**Orchestration note:** The CDEBite DAG is maintained in this repository and runs through a separate central Apache Airflow installation.

## 7. Repository Structure

```text
cdebite_data_platform/
│
├── config/
├── data_inventory/
├── databricks/
│   └── ingestion/
├── dbt_cdebite/
│   ├── models/
│   ├── macros/
│   └── tests/
├── docs/
├── infrastructure/
│   └── ecr/
├── ingestion/
│   ├── postgres/
│   ├── s3/
│   └── google_sheets/
├── orchestration/
│   └── dags/
├── scripts/
├── terraform/
├── tests/
├── Dockerfile
├── requirements.txt
├── requirements-dbt.txt
├── .gitignore
└── README.md
```

## 8. Execution Environment

### Python Environment

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install project dependencies:

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a local `.env` file containing the required connection configuration.

Expected variable names include:

```text
PERSONAL_AWS_ACCESS_KEY_ID
PERSONAL_AWS_SECRET_ACCESS_KEY
PERSONAL_AWS_REGION
DATABRICKS_SERVER_HOSTNAME
DATABRICKS_TOKEN
```

Keep credentials private. Never commit `.env` files, access keys or service account credentials to GitHub.

### Docker Image

Build the dedicated dbt image from the repository root:

```bash
docker build -t cdebite-dbt:latest .
```

The image contains dbt Core, the Databricks adapter and the dbt project.

### dbt Execution

The dbt project can be executed in its configured environment using:

```bash
dbt deps
dbt build
```

The Airflow pipeline executes the dbt build using the dedicated Docker image.

## 9. Testing and Validation

The project has undergone several implementation and validation activities.

- Supabase source connectivity and data profiling.
- Google Sheets extraction and profiling.
- AWS S3 Parquet discovery and ingestion.
- Databricks connectivity and file transfers.
- dbt model execution and testing.
- Airflow DAG validation.
- End-to-end pipeline execution.

### Latest Recorded dbt Build

The successful dbt build reported:

| Result | Count |
|---|---:|
| PASS | 180 |
| WARN | 0 |
| ERROR | 0 |
| SKIP | 0 |
| NO-OP | 0 |
| REUSED | 0 |
| **TOTAL** | **180** |

The complete 18-task Airflow pipeline also executed successfully.

## 10. Current Project Status

**Completed**
- Source discovery and initial profiling.
- Python ingestion scripts for all three source systems.
- AWS S3 Bronze data lake structure.
- Databricks file transfer scripts.
- Bronze source table registration.
- dbt staging, intermediate and Gold models.
- Docker-based dbt execution.
- Airflow pipeline orchestration.
- Successful end-to-end pipeline execution.
- Complete ECR image publishing and cloud deployment.
- Further S3 dataset profiling and validation.
- Additional documentation and deployment improvements.


## 12. Conclusion

The CDEBite Unified Data Platform demonstrates the integration of multiple operational data sources into a centralised analytics environment.

By combining Python ingestion, AWS S3, Databricks, dbt, Docker and Apache Airflow, the project establishes an automated data engineering pipeline that transforms raw operational data into structured analytical datasets and business performance marts.

The successful execution of the end-to-end pipeline provides a foundation for further improvements in scalability, deployment automation, data quality and analytics.