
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

## 2. Source System: AWS S3

Status: Pending discovery

## 3. Source System: Google Sheets

Status: Pending discovery
