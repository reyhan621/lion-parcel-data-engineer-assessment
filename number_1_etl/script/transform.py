def transform_data(rows):

    transformed_rows = []

    for row in rows:

        (
            transaction_id,
            customer_id,
            last_status,
            pos_origin,
            pos_destination,
            created_at,
            updated_at,
            deleted_at
        ) = row

        # Validate required fields
        if not transaction_id:
            raise ValueError("Transaction ID cannot be empty")

        if not customer_id:
            raise ValueError(
                f"Customer ID is missing: {transaction_id}"
            )

        if not created_at or not updated_at:
            raise ValueError(
                f"Timestamp is missing: {transaction_id}"
            )

        # Normalize string fields
        last_status = (
            last_status.strip().upper()
            if last_status else None
        )

        pos_origin = (
            pos_origin.strip()
            if pos_origin else None
        )

        pos_destination = (
            pos_destination.strip()
            if pos_destination else None
        )

        transformed_rows.append((
            transaction_id,
            customer_id,
            last_status,
            pos_origin,
            pos_destination,
            created_at,
            updated_at,
            deleted_at
        ))

    return transformed_rows
