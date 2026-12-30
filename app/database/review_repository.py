
from app.database.connection import get_connection


def submit_invoice_review(
    invoice_id,
    decision,
    reviewer_name,
    review_notes=None
):
    if decision not in ("approved", "rejected"):
        raise ValueError(
            "Decision must be 'approved' or 'rejected'."
        )

    if not reviewer_name or not reviewer_name.strip():
        raise ValueError("Reviewer name is required.")

    insert_review_query = """
        INSERT INTO document_processing.invoice_reviews (
            invoice_id,
            decision,
            reviewer_name,
            review_notes
        )
        VALUES (%s, %s, %s, %s)
        RETURNING
            id,
            invoice_id,
            decision,
            reviewer_name,
            review_notes,
            reviewed_at;
    """

    update_invoice_query = """
        UPDATE document_processing.invoices
        SET status = %s
        WHERE id = %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                update_invoice_query,
                (decision, invoice_id)
            )

            if cursor.rowcount == 0:
                raise ValueError("Invoice not found.")

            cursor.execute(
                insert_review_query,
                (
                    invoice_id,
                    decision,
                    reviewer_name.strip(),
                    review_notes
                )
            )

            review = cursor.fetchone()

    return {
        "review_id": review[0],
        "invoice_id": str(review[1]),
        "decision": review[2],
        "reviewer_name": review[3],
        "review_notes": review[4],
        "reviewed_at": review[5].isoformat()
    }


def get_pending_invoices(limit=50):

    if not isinstance(limit, int) or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    query = """
        SELECT
            i.id,
            i.invoice_number,
            i.supplier_name,
            i.customer_name,
            i.invoice_date,
            i.total,
            i.currency,
            i.status,
            i.original_filename,
            i.errors,
            i.warnings,
            i.created_at
        FROM document_processing.invoices AS i
        WHERE i.status IN ('needs_review', 'rejected')
          AND NOT EXISTS (
              SELECT 1
              FROM document_processing.invoice_reviews AS r
              WHERE r.invoice_id = i.id
          )
        ORDER BY i.created_at ASC
        LIMIT %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (limit,))
            rows = cursor.fetchall()

    pending_invoices = []

    for row in rows:
        pending_invoices.append({
            "invoice_id": str(row[0]),
            "invoice_number": row[1],
            "supplier_name": row[2],
            "customer_name": row[3],
            "invoice_date": row[4].isoformat()
            if row[4] else None,
            "total": str(row[5]) if row[5] is not None else None,
            "currency": row[6],
            "status": row[7],
            "original_filename": row[8],
            "errors": row[9],
            "warnings": row[10],
            "created_at": row[11].isoformat()
        })

    return {
        "count": len(pending_invoices),
        "invoices": pending_invoices
    }
