
# CDEBite Source Inventory

## 1. Source System: Supabase

### Source Overview

| Attribute | Details |
|---|---|
| Source Name | Supabase |
| Source Type | Cloud Database Platform |
| Database Engine | PostgreSQL |
| Database Name | postgres |
| PostgreSQL Version | 17.12 |
| Schema | cde_capstone_project |
| Connection Method | Python (psycopg2) |
| Connection Protocol | PostgreSQL |
| Security | SSL Required |
| Connection Status | Successful |

### Database Objects

The Supabase PostgreSQL database contains six
business tables in the `cde_capstone_project` schema.

| Table | Description |
|---|---|
| users | Customer information |
| restaurants | Restaurant information |
| orders | Customer orders and delivery details |
| order_items | Individual items within orders |
| payments | Payment transactions |
| couriers | Delivery personnel information |

### Schema Discovery

- [x] Database connectivity verified
- [x] Database and PostgreSQL version identified
- [x] Six business tables discovered
- [x] Column names and data types documented
- [x] Nullable columns identified
- [x] Primary keys verified
- [x] Foreign keys verified

### Primary Keys

| Table | Primary Key |
|---|---|
| users | user_id |
| restaurants | restaurant_id |
| orders | order_id |
| order_items | order_item_id |
| payments | payment_id |
| couriers | courier_id |

### Foreign Keys

| Child Table | Foreign Key | Parent Table |
|---|---|---|
| orders | user_id | users |
| orders | restaurant_id | restaurants |
| orders | courier_id | couriers |
| order_items | order_id | orders |
| payments | order_id | orders |

### Data Quality Assessment

#### Record Counts

| Table | Records |
|---|---:|
| couriers | 150 |
| order_items | 38,754 |
| orders | 15,500 |
| payments | 17,327 |
| restaurants | 120 |
| users | 2,000 |
| **Total** | **73,851** |

#### NULL Value Findings

NULL values were identified in six columns
within the orders table.

| Column | NULL Count |
|---|---:|
| courier_id | 437 |
| promo_code | 11,217 |
| preparing_at | 437 |
| picked_up_at | 2,279 |
| delivered_at | 3,098 |
| cancelled_at | 14,402 |

No NULL values were detected in the other five tables.

#### Initial Assessment

Some NULL values may represent legitimate business
scenarios, such as orders without assigned couriers,
orders without promotional codes, or orders that
have not reached a particular delivery stage.

Further investigation against order_status is required.


#### Order Status Profiling

Five distinct order statuses were identified.

| Status | Order Count |
|---|---:|
| delivered | 12,402 |
| cancelled | 1,098 |
| picked_up | 819 |
| preparing | 744 |
| placed | 437 |
| **Total** | **15,500** |

#### Initial Findings

- Placed orders have no courier or preparation timestamp.
- Preparing orders have preparation timestamps but no pickup or delivery timestamps.
- Picked-up orders have pickup timestamps but no delivery timestamps.
- Delivered orders have pickup and delivery timestamps.
- Cancelled orders have cancellation timestamps and no pickup or delivery timestamps.

The observed NULL values appear consistent with the
order lifecycle. Further chronological validation
will be performed during data-quality testing.


#### Primary Key Duplicate Detection

Duplicate checks were performed on all six
business tables.

| Table | Primary Key | Duplicate Count |
|---|---|---:|
| couriers | courier_id | 0 |
| order_items | order_item_id | 0 |
| orders | order_id | 0 |
| payments | payment_id | 0 |
| restaurants | restaurant_id | 0 |
| users | user_id | 0 |

Result: No duplicate primary-key values were detected.

#### Foreign Key Referential Integrity

Referential integrity checks were performed on all
five foreign-key relationships.

| Relationship | Orphan Records |
|---|---:|
| orders.user_id -> users.user_id | 0 |
| orders.restaurant_id -> restaurants.restaurant_id | 0 |
| orders.courier_id -> couriers.courier_id | 0 |
| order_items.order_id -> orders.order_id | 0 |
| payments.order_id -> orders.order_id | 0 |

Result: No orphan records were detected.

All non-NULL foreign-key values successfully
matched records in their respective parent tables.
---
#### Timestamp Chronology Validation

Five timestamp chronology checks were performed
on the orders table.

| Validation Rule | Invalid Records |
|---|---:|
| preparing_at before placed_at | 0 |
| picked_up_at before preparing_at | 0 |
| delivered_at before picked_up_at | 0 |
| cancelled_at before placed_at | 0 |
| cancelled_at before preparing_at | 0 |

Result: No timestamp chronology violations
were detected.

The observed order timestamps follow the
expected event sequence.

#### Financial Data Validation

Financial data validation was performed on the
`orders` and `payments` tables to assess the
consistency and reliability of financial records.

**Validation Results**

| Validation Check | Records with Issues |
|---|---:|
| Order total calculation discrepancies | 0 |
| Orders with negative financial amounts | 0 |
| Payments with negative amounts | 0 |
| Orders with payment-total differences | 1,098 |

**Validation Details**

1. Order totals were checked against the formula:

   `total_amount = subtotal_amount + delivery_fee - discount_amount`

   No discrepancies were identified.

2. Negative values were checked across order
   financial amounts and payment amounts.
   No negative values were identified.

3. Successful payment amounts were compared
   against the corresponding order totals.

   A difference was identified in 1,098 orders.
   Further investigation is required to establish
   whether these differences relate to cancelled
   orders, unsuccessful payment attempts,
   refunds, or other payment scenarios.

**Initial Assessment**

The order total calculations and negative-value
checks passed successfully.

The payment reconciliation check requires
further investigation before the payment data
can be considered fully validated.

## 2. Source System: AWS S3

### Source Overview

| Attribute | Details |
|---|---|
| Source system | Amazon Web Services (AWS) S3 |
| Storage type | Cloud object storage |
| Bucket name | `cde-capstone-project` |
| AWS region | `eu-central-1` (Frankfurt) |
| Parent directory | `cdebite/` |
| Data format | Apache Parquet |
| Compression | Snappy |
| Partitioning strategy | Year / Month / Day |
| Ingestion pattern | Daily partitioned files |
| Discovery status | Initial discovery completed |

### Dataset Inventory

Two datasets were identified within the S3 bucket.

| Dataset | S3 Prefix | Format | Observed files |
|---|---|---|---:|
| App Events | `cdebite/app_events/` | Snappy Parquet | 31 |
| Driver GPS Pings | `cdebite/driver_gps_pings/` | Snappy Parquet | 31 |
| **Total** | | | **62** |

### File Format and Storage Characteristics

**Parquet**

- Columnar storage format.
- Suitable for analytical workloads.
- Supports schema information within the file metadata.
- Enables efficient column-based data retrieval.

**Snappy Compression**

- Reduces storage requirements.
- Provides fast compression and decompression.
- Commonly used with Parquet datasets.

### Schema Discovery

Schema discovery is pending successful inspection of the Parquet files.

| Dataset | Column names | Data types | Row count |
|---|---|---|---|
| App Events | Pending | Pending | Pending |
| Driver GPS Pings | Pending | Pending | Pending |

### Initial Data Quality and Profiling Status

| Profiling activity | Status |
|---|---|
| S3 connectivity | Completed |
| Bucket identification | Completed |
| Dataset identification | Completed |
| Folder hierarchy discovery | Completed |
| Date partition discovery | Completed |
| File format identification | Completed |
| Compression identification | Completed |
| File size profiling | In progress |
| Complete file count verification | Pending |
| Column and data type discovery | Pending |
| Sample record inspection | Pending |
| Null value analysis | Pending |
| Duplicate record analysis | Pending |
| Data consistency checks | Pending |


## 3. Source System: Google Sheets

### Source Overview

- Source system: Google Drive
- Access method: Google Drive API
- Authentication: Google Cloud service account
- Python libraries: pandas, openpyxl, google-api-python-client, google-auth
- File format: Excel (.xlsx)
- Accessible Drive files: 5
- Spreadsheet workbooks discovered: 4
- Worksheets discovered: 4
- Total data rows: 4,379
- Total columns: 30

### Workbook Inventory

| Workbook | Worksheet | Rows | Columns |
|---|---|---:|---:|
| support_refunds_disputes.xlsx | Sheet1 | 662 | 6 |
| restuarant_commission_contracts.xlsx | Sheet1 | 240 | 7 |
| marketing_campaigns_promos.xlsx | Sheet1 | 5 | 9 |
| courier_shifts_incentives.xlsx | Sheet1 | 3,472 | 8 |

### Initial Data Quality Assessment

- Missing values: 0 across all four workbooks.
- Duplicate complete rows: 0 across all four workbooks.

### Discovery Status

Successfully authenticated with Google Drive and
downloaded and inspected all four accessible Excel workbooks.

Further profiling is required to validate business keys,
data types, relationships and business rules.

