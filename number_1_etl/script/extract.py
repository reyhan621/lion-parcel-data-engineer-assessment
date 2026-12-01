from datetime import timedelta


def get_watermark(dwh_conn):
    query = """
        SELECT last_successful_updated_at
        FROM etl_watermarks
        WHERE pipeline_name = %s;
    """

    with dwh_conn.cursor() as cursor:
        cursor.execute(
            query,
            ("retail_transaction_etl",)
        )
        result = cursor.fetchone()

    return result[0] if result else None


def extract_data(source_conn, watermark, overlap_minutes=5):

    query = """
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
    """

    if watermark is not None:
        query += " WHERE updated_at >= %s"

        params = (
            watermark - timedelta(minutes=overlap_minutes),
        )
    else:
        params = ()

    query += " ORDER BY updated_at, id"

    with source_conn.cursor() as cursor:
        cursor.execute(query, params)
        rows = cursor.fetchall()

    return rows
