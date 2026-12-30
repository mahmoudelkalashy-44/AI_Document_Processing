
from app.database.connection import get_connection


def find_duplicate_invoice(invoice_number, supplier_name):

    query = """
        SELECT
            id,
            invoice_number,
            supplier_name,
            total,
            currency,
            created_at
        FROM document_processing.invoices
        WHERE LOWER(TRIM(invoice_number)) = LOWER(TRIM(%s))
          AND LOWER(TRIM(supplier_name)) = LOWER(TRIM(%s))
        LIMIT 1;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                query,
                (invoice_number, supplier_name)
            )

            duplicate = cursor.fetchone()

    if duplicate:
        return {
            "is_duplicate": True,
            "existing_invoice": {
                "id": str(duplicate[0]),
                "invoice_number": duplicate[1],
                "supplier_name": duplicate[2],
                "total": str(duplicate[3]) if duplicate[3] is not None else None,
                "currency": duplicate[4],
                "created_at": duplicate[5].isoformat()
                if duplicate[5] else None
            }
        }

    return {
        "is_duplicate": False,
        "existing_invoice": None
    }
