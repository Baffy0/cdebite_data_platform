
import os
import psycopg2
from dotenv import load_dotenv


# Load environment variables
load_dotenv()


# Database connection configuration
DB_CONFIG = {
    "host": os.getenv("SUPABASE_HOST"),
    "port": os.getenv("SUPABASE_PORT", 5432),
    "database": os.getenv("SUPABASE_DB"),
    "user": os.getenv("SUPABASE_USER"),
    "password": os.getenv("SUPABASE_PASSWORD"),
    "sslmode": "require"
}


def test_connection():
    connection = None

    try:
        # Connect to Supabase PostgreSQL
        connection = psycopg2.connect(**DB_CONFIG)

        print("=" * 60)
        print("SUCCESSFULLY CONNECTED TO SUPABASE POSTGRESQL")
        print("=" * 60)

        with connection.cursor() as cursor:

            # 1. Check database, schema, and version
            print("\n1. Database Information:")

            cursor.execute("""
                SELECT
                    current_database(),
                    current_schema(),
                    version();
            """)

            result = cursor.fetchone()

            print("Database:", result[0])
            print("Schema:", result[1])
            print("PostgreSQL version:", result[2])

            # 2. List all business tables
            print("\n2. Tables in Database:")

            cursor.execute("""
                SELECT
                    table_schema,
                    table_name,
                    table_type
                FROM information_schema.tables
                WHERE table_schema = 'cde_capstone_project'
                ORDER BY table_name;
            """)

            tables = cursor.fetchall()

            if tables:
                for schema, name, table_type in tables:
                    print(f"- {schema}.{name} ({table_type})")
            else:
                print("No tables found.")

            # 3. Discover columns and data types
            print("\n3. Column Information:")

            cursor.execute("""
                SELECT
                    table_schema,
                    table_name,
                    column_name,
                    data_type,
                    is_nullable,
                    ordinal_position
                FROM information_schema.columns
                WHERE table_schema = 'cde_capstone_project'
                ORDER BY
                    table_name,
                    ordinal_position;
            """)

            columns = cursor.fetchall()

            for schema, table, column, data_type, nullable, position in columns:
                print(
                    f"{schema}.{table} | "
                    f"Column: {column} | "
                    f"Type: {data_type} | "
                    f"Nullable: {nullable}"
                )

             # 4. Discover primary keys and foreign keys
            print("\n4. Primary and Foreign Key Constraints:")

            cursor.execute("""
                SELECT
                    con.contype,
                    tbl.relname AS table_name,
                    att.attname AS column_name,
                    ref.relname AS referenced_table,
                    ref_att.attname AS referenced_column
                FROM pg_constraint con

                JOIN pg_class tbl
                    ON con.conrelid = tbl.oid

                JOIN pg_namespace ns
                    ON tbl.relnamespace = ns.oid

                JOIN pg_attribute att
                    ON att.attrelid = tbl.oid
                    AND att.attnum = ANY(con.conkey)

                LEFT JOIN pg_class ref
                    ON con.confrelid = ref.oid

                LEFT JOIN pg_attribute ref_att
                    ON ref_att.attrelid = ref.oid
                    AND ref_att.attnum = ANY(con.confkey)

                WHERE ns.nspname = 'cde_capstone_project'
                  AND con.contype IN ('p', 'f')

                ORDER BY tbl.relname, con.contype;
            """)

            constraints = cursor.fetchall()

            if constraints:
                for row in constraints:
                    constraint_type, table, column, ref_table, ref_column = row

                    if constraint_type == "p":
                        print(f"PRIMARY KEY: {table}.{column}")

                    elif constraint_type == "f":
                        print(
                            f"FOREIGN KEY: {table}.{column} "
                            f"-> {ref_table}.{ref_column}"
                        )
            else:
                print("No primary or foreign key constraints declared.")
            
            # 5. Record counts for all business tables
            print("\n" + "=" * 60)
            print("RECORD COUNTS")
            print("=" * 60)

            tables = [
                "couriers",
                "order_items",
                "orders",
                "payments",
                "restaurants",
                "users"
            ]

            for table in tables:
                cursor.execute(f"""
                    SELECT COUNT(*)
                    FROM cde_capstone_project."{table}";
                """)

                count = cursor.fetchone()[0]

                print(f"{table}: {count:,} records")
            
        
            # 6. NULL value profiling
            print("\n" + "=" * 60)
            print("NULL VALUE PROFILING")
            print("=" * 60)

            for table in tables:
                cursor.execute(f"""
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'cde_capstone_project'
                    AND table_name = %s
                    ORDER BY ordinal_position;
                """, (table,))

                columns = cursor.fetchall()

                print(f"\nTable: {table}")

                for column in columns:
                    column_name = column[0]

                    cursor.execute(f"""
                        SELECT COUNT(*)
                        FROM cde_capstone_project."{table}"
                        WHERE "{column_name}" IS NULL;
                    """)

                    null_count = cursor.fetchone()[0]

                    if null_count > 0:
                        print(f"{column_name}: {null_count:,} NULL values")


            # 7. Order status profiling
            print("\n" + "=" * 60)
            print("ORDER STATUS PROFILING")
            print("=" * 60)

            cursor.execute("""
                SELECT
                    order_status,
                    COUNT(*) AS total_orders,
                    COUNT(*) FILTER (
                        WHERE courier_id IS NULL
                    ) AS missing_courier,
                    COUNT(*) FILTER (
                        WHERE preparing_at IS NULL
                    ) AS missing_preparing_time,
                    COUNT(*) FILTER (
                        WHERE picked_up_at IS NULL
                    ) AS missing_pickup_time,
                    COUNT(*) FILTER (
                        WHERE delivered_at IS NULL
                    ) AS missing_delivery_time,
                    COUNT(*) FILTER (
                        WHERE cancelled_at IS NULL
                    ) AS missing_cancellation_time
                FROM cde_capstone_project.orders
                GROUP BY order_status
                ORDER BY order_status;
            """)

            for row in cursor.fetchall():
                print(
                    f"\nStatus: {row[0]}"
                    f"\nTotal orders: {row[1]:,}"
                    f"\nMissing courier: {row[2]:,}"
                    f"\nMissing preparing time: {row[3]:,}"
                    f"\nMissing pickup time: {row[4]:,}"
                    f"\nMissing delivery time: {row[5]:,}"
                    f"\nMissing cancellation time: {row[6]:,}"
                )


            # 8. Primary key duplicate detection
            print("\n" + "=" * 60)
            print("PRIMARY KEY DUPLICATE DETECTION")
            print("=" * 60)

            primary_keys = {
                "couriers": "courier_id",
                "order_items": "order_item_id",
                "orders": "order_id",
                "payments": "payment_id",
                "restaurants": "restaurant_id",
                "users": "user_id"
            }

            for table, primary_key in primary_keys.items():
                cursor.execute(f"""
                    SELECT
                        COUNT(*) - COUNT(DISTINCT "{primary_key}")
                    FROM cde_capstone_project."{table}";
                """)

                duplicate_count = cursor.fetchone()[0]

                print(
                    f"{table}.{primary_key}: "
                    f"{duplicate_count:,} duplicate values"
                )


            # 9. Foreign key referential integrity checks
            print("\n" + "=" * 60)
            print("FOREIGN KEY REFERENTIAL INTEGRITY")
            print("=" * 60)

            foreign_key_checks = [
                ("orders", "user_id", "users", "user_id"),
                ("orders", "restaurant_id", "restaurants", "restaurant_id"),
                ("orders", "courier_id", "couriers", "courier_id"),
                ("order_items", "order_id", "orders", "order_id"),
                ("payments", "order_id", "orders", "order_id")
            ]

            for child_table, child_column, parent_table, parent_column in foreign_key_checks:

                cursor.execute(f"""
                    SELECT COUNT(*)
                    FROM cde_capstone_project."{child_table}" child
                    LEFT JOIN cde_capstone_project."{parent_table}" parent
                        ON child."{child_column}" = parent."{parent_column}"
                    WHERE parent."{parent_column}" IS NULL
                    AND child."{child_column}" IS NOT NULL;
                """)

                orphan_count = cursor.fetchone()[0]

                print(
                    f"{child_table}.{child_column} -> "
                    f"{parent_table}.{parent_column}: "
                    f"{orphan_count:,} orphan records"
                )

                        # 10. Timestamp chronology validation
            print("\n" + "=" * 60)
            print("TIMESTAMP CHRONOLOGY VALIDATION")
            print("=" * 60)

            timestamp_checks = [
                (
                    "preparing_at before placed_at",
                    "preparing_at < placed_at"
                ),
                (
                    "picked_up_at before preparing_at",
                    "picked_up_at < preparing_at"
                ),
                (
                    "delivered_at before picked_up_at",
                    "delivered_at < picked_up_at"
                ),
                (
                    "cancelled_at before placed_at",
                    "cancelled_at < placed_at"
                ),
                (
                    "cancelled_at before preparing_at",
                    "cancelled_at < preparing_at"
                )
            ]

            for description, condition in timestamp_checks:

                cursor.execute(f"""
                    SELECT COUNT(*)
                    FROM cde_capstone_project.orders
                    WHERE {condition};
                """)

                invalid_count = cursor.fetchone()[0]

                print(
                    f"{description}: "
                    f"{invalid_count:,} invalid records"
                )
            
            
            #11: Financial Data Validation
            print("\n" + "=" * 60)
            print("FINANCIAL DATA VALIDATION")
            print("=" * 60)

            # 1. Check whether order totals match the expected calculation.
            # Expected formula: subtotal + delivery fee - discount.

            cursor.execute("""
                SELECT COUNT(*)
                FROM cde_capstone_project.orders
                WHERE ABS(
                    total_amount -
                    (subtotal_amount + delivery_fee - discount_amount)
                ) > 0.01;
            """)

            total_mismatches = cursor.fetchone()[0]

            print(
                "\nOrder total calculation discrepancies:",
                f"{total_mismatches:,}"
            )

            # 2. Check for negative financial values in orders.
            cursor.execute("""
                SELECT COUNT(*)
                FROM cde_capstone_project.orders
                WHERE subtotal_amount < 0
                   OR delivery_fee < 0
                   OR discount_amount < 0
                   OR total_amount < 0;
            """)

            negative_order_amounts = cursor.fetchone()[0]

            print(
                "Orders with negative financial amounts:",
                f"{negative_order_amounts:,}"
            )

            # 3. Check for negative payment amounts.

            cursor.execute("""
                SELECT COUNT(*)
                FROM cde_capstone_project.payments
                WHERE amount < 0;
            """)

            negative_payments = cursor.fetchone()[0]

            print(
                "Payments with negative amounts:",
                f"{negative_payments:,}"
            )

            # 4. Compare successful payment totals with order totals.
            # This is an investigation, not an automatic failure:
            # orders may have multiple payment attempts.

            cursor.execute("""
                SELECT COUNT(*)
                FROM (
                    SELECT
                        o.order_id,
                        o.total_amount,
                        SUM(
                            CASE
                                WHEN LOWER(p.payment_status)
                                     IN ('successful', 'succeeded', 'paid')
                                THEN p.amount
                                ELSE 0
                            END
                        ) AS successful_payment_total
                    FROM cde_capstone_project.orders o
                    LEFT JOIN cde_capstone_project.payments p
                        ON o.order_id = p.order_id
                    GROUP BY o.order_id, o.total_amount
                ) payment_summary
                WHERE ABS(
                    total_amount - successful_payment_total
                ) > 0.01;
            """)

            payment_discrepancies = cursor.fetchone()[0]

            print(
                "Orders with payment-total differences:",
                f"{payment_discrepancies:,}"
            )
    
    except Exception as error:
        print("\nDatabase connection failed:", error)

    finally:
        if connection:
            connection.close()
            print("\nDatabase connection closed.")


if __name__ == "__main__":
    test_connection()
