from db_connection import (
    get_source_connection,
    get_dwh_connection
)

from extract import (
    get_watermark,
    extract_data
)

from transform import transform_data
from load import load_data


def run_etl():

    source_conn = None
    dwh_conn = None

    try:
        print("Starting Retail Transaction ETL...")

        # Connect databases
        source_conn = get_source_connection()
        dwh_conn = get_dwh_connection()

        print("Database connections established.")

        # Get previous watermark
        watermark = get_watermark(dwh_conn)

        print(f"Previous watermark: {watermark}")

        # Extract
        extracted_data = extract_data(
            source_conn,
            watermark,
            overlap_minutes=5
        )

        print(
            f"Extracted records: {len(extracted_data)}"
        )

        # Transform
        transformed_data = transform_data(
            extracted_data
        )

        print(
            f"Transformed records: {len(transformed_data)}"
        )

        # Load
        loaded_count = load_data(
            dwh_conn,
            transformed_data
        )

        print(f"Loaded records: {loaded_count}")

        print("ETL completed successfully!")

    except Exception as error:
        print(f"ETL FAILED: {error}")
        raise

    finally:
        if source_conn:
            source_conn.close()

        if dwh_conn:
            dwh_conn.close()


if __name__ == "__main__":
    run_etl()
