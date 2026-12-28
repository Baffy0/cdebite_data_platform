import pandas as pd
from uuid import uuid4

from ingestion.postgres.extract_couriers import convert_uuid_columns
from ingestion.postgres.extract_orders import convert_uuid_columns as convert_orders
from ingestion.postgres.extract_order_items import convert_uuid_columns as convert_order_items
from ingestion.postgres.extract_payments import convert_uuid_columns as convert_payments
from ingestion.postgres.extract_restaurants import convert_uuid_columns as convert_restaurants
from ingestion.postgres.extract_user import convert_uuid_columns as convert_users


def create_test_dataframe():
    """Create sample data containing a UUID and ordinary values."""
    record_id = uuid4()

    df = pd.DataFrame({
        "id": [record_id],
        "name": ["John"],
        "status": [None]
    })

    return df, record_id


def assert_uuid_conversion(convert_function):
    """Verify that UUID values are converted to strings."""
    df, record_id = create_test_dataframe()

    result = convert_function(df)

    assert isinstance(result.loc[0, "id"], str)
    assert result.loc[0, "id"] == str(record_id)
    assert result.loc[0, "name"] == "John"
    assert pd.isna(result.loc[0, "status"])


def test_couriers_uuid_conversion():
    assert_uuid_conversion(convert_uuid_columns)


def test_orders_uuid_conversion():
    assert_uuid_conversion(convert_orders)


def test_order_items_uuid_conversion():
    assert_uuid_conversion(convert_order_items)


def test_payments_uuid_conversion():
    assert_uuid_conversion(convert_payments)


def test_restaurants_uuid_conversion():
    assert_uuid_conversion(convert_restaurants)


def test_users_uuid_conversion():
    assert_uuid_conversion(convert_users)