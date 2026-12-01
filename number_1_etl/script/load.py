from psycopg2.extras import execute_values

PIPELINE_NAME = "retail_transaction_etl"


def load_data(dwh_conn, rows):

    upsert_query = """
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
              fact_retail_transactions.updated_at;
    """

    watermark_query = """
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
            last_run_at = CURRENT_TIMESTAMP;
    """

    with dwh_conn:
        with dwh_conn.cursor() as cursor:

            if rows:
                values = rows

                execute_values(
                    cursor,
                    upsert_query,
                    values,
                    template=(
                        "(%s, %s, %s, %s, %s, %s, %s, %s, "
                        "CURRENT_TIMESTAMP)"
                    ),
                    page_size=500
                )

                max_updated_at = max(
                    row[6] for row in rows
                )

                cursor.execute(
                    watermark_query,
                    (PIPELINE_NAME, max_updated_at)
                )

            else:
                cursor.execute(
                    """
                    UPDATE etl_watermarks
                    SET last_run_at = CURRENT_TIMESTAMP
                    WHERE pipeline_name = %s;
                    """,
                    (PIPELINE_NAME,)
                )

    return len(rows)
