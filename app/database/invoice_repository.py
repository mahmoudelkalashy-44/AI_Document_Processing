
from psycopg.types.json import Json
from psycopg.errors import UniqueViolation

from app.database.connection import get_connection


def save_invoice(
    invoice_id,
    invoice_data,
    validation_result,
    original_filename,
    saved_filename,
    extracted_text
):
    invoice_query = """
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

    insert_invoice_query = """
        INSERT INTO document_processing.invoices (
            id,
            invoice_number,
            supplier_name,
            customer_name,
            invoice_date,
            due_date,
            currency,
            subtotal,
            tax,
            total,
            balance_due,
            status,
            original_filename,
            saved_filename,
            extracted_text,
            errors,
            warnings
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s, %s
        )
    """

    insert_items_query = """
        INSERT INTO document_processing.invoice_items (
            invoice_id,
            description,
            quantity,
            unit_price,
            amount
        )
        VALUES (%s, %s, %s, %s, %s)
    """

    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:

                if invoice_data.invoice_number and invoice_data.supplier_name:
                    cursor.execute(
                        invoice_query,
                        (
                            invoice_data.invoice_number,
                            invoice_data.supplier_name
                        )
                    )

                    duplicate = cursor.fetchone()

                    if duplicate:
                        return {
                            "status": "duplicate",
                            "is_duplicate": True,
                            "message": "Invoice already exists.",
                            "existing_invoice": {
                                "id": str(duplicate[0]),
                                "invoice_number": duplicate[1],
                                "supplier_name": duplicate[2],
                                "total": str(duplicate[3])
                                if duplicate[3] is not None else None,
                                "currency": duplicate[4],
                                "created_at": duplicate[5].isoformat()
                                if duplicate[5] else None
                            }
                        }

                cursor.execute(
                    insert_invoice_query,
                    (
                        invoice_id,
                        invoice_data.invoice_number,
                        invoice_data.supplier_name,
                        invoice_data.customer_name,
                        invoice_data.invoice_date,
                        invoice_data.due_date,
                        invoice_data.currency,
                        invoice_data.subtotal,
                        invoice_data.tax,
                        invoice_data.total,
                        invoice_data.balance_due,
                        "needs_review",
                        original_filename,
                        saved_filename,
                        extracted_text,
                        Json(validation_result["errors"]),
                        Json(validation_result["warnings"]),
                    )
                )

                for item in invoice_data.items:
                    cursor.execute(
                        insert_items_query,
                        (
                            invoice_id,
                            item.description,
                            item.quantity,
                            item.unit_price,
                            item.amount,
                        )
                    )

    except UniqueViolation:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    invoice_query,
                    (
                        invoice_data.invoice_number,
                        invoice_data.supplier_name
                    )
                )
                duplicate = cursor.fetchone()

                if duplicate:
                    return {
                        "status": "duplicate",
                        "is_duplicate": True,
                        "message": "Invoice already exists.",
                        "existing_invoice": {
                            "id": str(duplicate[0]),
                            "invoice_number": duplicate[1],
                            "supplier_name": duplicate[2],
                            "total": str(duplicate[3])
                            if duplicate[3] is not None else None,
                            "currency": duplicate[4],
                            "created_at": duplicate[5].isoformat()
                            if duplicate[5] else None
                        }
                    }

        raise

    return {
        "status": "success",
        "is_duplicate": False,
        "invoice_id": str(invoice_id),
        "items_saved": len(invoice_data.items)
    }
