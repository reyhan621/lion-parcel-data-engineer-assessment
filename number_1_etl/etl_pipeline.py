
import os
import logging
from pathlib import Path

import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

PIPELINE_NAME = "retail_transaction_etl"
OVERLAP_MINUTES = int(os.getenv("ETL_OVERLAP_MINUTES", "5"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(BASE_DIR / "etl_pipeline.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_connection(prefix, database):
    return psycopg2.connect(
        host=os.getenv(f"{prefix}_DB_HOST", "localhost"),
        port=os.getenv(f"{prefix}_DB_PORT", "5432"),
        dbname=database,
        user=os.getenv(f"{prefix}_DB_USER"),
        password=os.getenv(f"{prefix}_DB_PASSWORD")
    )


def get_source_connection():
    return get_connection("SOURCE", os.getenv("SOURCE_DB_NAME"))


def get_dwh_connection():
    return get_connection("DWH", os.getenv("DWH_DB_NAME"))


# ==========================================
# 3. GET WATERMARK
# ==========================================

def get_watermark(dwh_conn):
    with dwh_conn.cursor() as cursor:
        cursor.execute("""
            SELECT last_successful_updated_at
            FROM etl_watermarks
            WHERE pipeline_name = %s
        """, (PIPELINE_NAME,))

        result = cursor.fetchone()

    return result[0] if result else None


# ==========================================
# 4. EXTRACT
# ==========================================

def extract_data(source_conn, watermark):
    with source_conn.cursor() as cursor:

        if watermark is None:
            logger.info("Initial load: extracting all source records")

            cursor.execute("""
                SELECT
                    id,
                    customer_id,
                    last_status,
                    pos_origin,
                    pos_destination,
                    created_at,
                    updated_at,
                    deleted_at
                FROM retail_transactions
                ORDER BY updated_at
            """)

        else:
            logger.info("Incremental load started")

            cursor.execute("""
                SELECT
                    id,
                    customer_id,
                    last_status,
                    pos_origin,
                    pos_destination,
                    created_at,
                    updated_at,
                    deleted_at
                FROM retail_transactions
                WHERE updated_at >=
                    %s - (%s * INTERVAL '1 minute')
                ORDER BY updated_at
            """, (watermark, OVERLAP_MINUTES))

        rows = cursor.fetchall()

    logger.info("Extracted %s records", len(rows))
    return rows


# ==========================================
# 5. TRANSFORM
# ==========================================

def transform_data(rows):
    transformed = []

    for row in rows:
        (
            transaction_id,
            customer_id,
            status,
            origin,
            destination,
            created_at,
            updated_at,
            deleted_at
        ) = row

        if not transaction_id or not customer_id:
            logger.warning("Skipping invalid record")
            continue

        if not created_at or not updated_at:
            logger.warning(
                "Skipping record with missing timestamp: %s",
                transaction_id
            )
            continue

        transformed.append((
            transaction_id,
            customer_id,
            status.strip().upper() if status else None,
            origin.strip() if origin else None,
            destination.strip() if destination else None,
            created_at,
            updated_at,
            deleted_at
        ))

    logger.info("Transformed %s records", len(transformed))
    return transformed


# ==========================================
# 6. LOAD / UPSERT
# ==========================================

def load_data(dwh_conn, rows):
    if not rows:
        logger.info("No new or updated records to load")
        return 0

    query = """
        INSERT INTO fact_retail_transactions (
            id,
            customer_id,
            last_status,
            pos_origin,
            pos_destination,
            created_at,
            updated_at,
            deleted_at,
            dw_loaded_at
        )
        VALUES %s

        ON CONFLICT (id)
        DO UPDATE SET
            customer_id = EXCLUDED.customer_id,
            last_status = EXCLUDED.last_status,
            pos_origin = EXCLUDED.pos_origin,
            pos_destination = EXCLUDED.pos_destination,
            created_at = EXCLUDED.created_at,
            updated_at = EXCLUDED.updated_at,
            deleted_at = EXCLUDED.deleted_at,
            dw_loaded_at = CURRENT_TIMESTAMP

        WHERE EXCLUDED.updated_at >=
            fact_retail_transactions.updated_at
    """

    with dwh_conn.cursor() as cursor:
        execute_values(
            cursor,
            query,
            rows,
            template="(%s,%s,%s,%s,%s,%s,%s,%s,CURRENT_TIMESTAMP)"
        )

    logger.info("Loaded/upserted %s extracted records", len(rows))
    return len(rows)


# ==========================================
# 7. UPDATE WATERMARK
# ==========================================

def update_watermark(dwh_conn, rows):
    with dwh_conn.cursor() as cursor:

        if rows:
            max_updated_at = max(row[6] for row in rows)

            cursor.execute("""
                INSERT INTO etl_watermarks (
                    pipeline_name,
                    last_successful_updated_at,
                    last_run_at
                )
                VALUES (%s, %s, CURRENT_TIMESTAMP)

                ON CONFLICT (pipeline_name)
                DO UPDATE SET
                    last_successful_updated_at =
                        GREATEST(
                            etl_watermarks.last_successful_updated_at,
                            EXCLUDED.last_successful_updated_at
                        ),
                    last_run_at = CURRENT_TIMESTAMP
            """, (PIPELINE_NAME, max_updated_at))

        else:
            cursor.execute("""
                INSERT INTO etl_watermarks (
                    pipeline_name,
                    last_successful_updated_at,
                    last_run_at
                )
                VALUES (%s, NULL, CURRENT_TIMESTAMP)

                ON CONFLICT (pipeline_name)
                DO UPDATE SET
                    last_run_at = CURRENT_TIMESTAMP
            """, (PIPELINE_NAME,))

    logger.info("Watermark updated")


# ==========================================
# 8. MAIN PIPELINE
# ==========================================

def main():
    source_conn = None
    dwh_conn = None

    try:
        logger.info("========== ETL STARTED ==========")

        source_conn = get_source_connection()
        dwh_conn = get_dwh_connection()

        watermark = get_watermark(dwh_conn)

        rows = extract_data(source_conn, watermark)
        transformed_rows = transform_data(rows)

        # Data and watermark are committed atomically.
        with dwh_conn:
            load_data(dwh_conn, transformed_rows)
            update_watermark(dwh_conn, transformed_rows)

        logger.info("========== ETL SUCCESS ==========")

    except Exception:
        logger.exception("ETL FAILED")
        raise

    finally:
        if source_conn:
            source_conn.close()

        if dwh_conn:
            dwh_conn.close()


if __name__ == "__main__":
    main()
