from decimal import Decimal

from app.schemas.invoice import InvoiceData


def validate_invoice(invoice: InvoiceData) -> dict:
    errors = []
    warnings = []

    # 1. Check required invoice fields
    if not invoice.invoice_number:
        errors.append("Invoice number is missing.")

    if not invoice.supplier_name:
        errors.append("Supplier name is missing.")

    if invoice.total is None:
        errors.append("Invoice total is missing.")

    # 2. Check negative monetary values
    monetary_fields = {
        "subtotal": invoice.subtotal,
        "tax": invoice.tax,
        "total": invoice.total,
        "balance_due": invoice.balance_due,
    }

    for field_name, value in monetary_fields.items():
        if value is not None and value < Decimal("0"):
            errors.append(
                f"{field_name} cannot be negative."
            )

    # 3. Check invoice item values
    for index, item in enumerate(invoice.items, start=1):

        if item.quantity is not None and item.quantity <= 0:
            errors.append(
                f"Item {index}: quantity must be greater than zero."
            )

        if item.unit_price is not None and item.unit_price < 0:
            errors.append(
                f"Item {index}: unit price cannot be negative."
            )

        if item.amount is not None and item.amount < 0:
            errors.append(
                f"Item {index}: amount cannot be negative."
            )

    # 4. Check subtotal against item amounts
    item_amounts = [
        item.amount
        for item in invoice.items
        if item.amount is not None
    ]

    if invoice.subtotal is not None and item_amounts:
        calculated_subtotal = sum(item_amounts, Decimal("0"))

        if calculated_subtotal != invoice.subtotal:
            warnings.append(
                "Sum of item amounts does not match invoice subtotal."
            )

    # 5. Check total calculation
    if invoice.subtotal is not None and invoice.tax is not None:
        calculated_total = invoice.subtotal + invoice.tax

        if invoice.total is not None and calculated_total != invoice.total:
            warnings.append(
                "Subtotal plus tax does not match invoice total."
            )

    # 6. Check balance due
    if (
        invoice.balance_due is not None
        and invoice.total is not None
        and invoice.balance_due > invoice.total
    ):
        warnings.append(
            "Balance due is greater than invoice total."
        )

    # 7. Determine invoice status
    if errors:
        status = "rejected"

    elif warnings:
        status = "needs_review"

    else:
        status = "valid"

    return {
        "status": status,
        "is_valid": status == "valid",
        "errors": errors,
        "warnings": warnings,
    }