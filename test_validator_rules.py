from decimal import Decimal

from app.schemas.invoice import InvoiceData, InvoiceItem
from app.services.invoice_validator import validate_invoice


invoice_1 = InvoiceData(
    supplier_name="Test Supplier",
    total=Decimal("100")
)

invoice_2 = InvoiceData(
    invoice_number="INV-002",
    supplier_name="Test Supplier",
    total=Decimal("-100")
)

invoice_3 = InvoiceData(
    invoice_number="INV-003",
    supplier_name="Test Supplier",
    total=Decimal("100"),
    items=[
        InvoiceItem(
            description="Product",
            quantity=Decimal("0"),
            amount=Decimal("100")
        )
    ]
)

invoice_4 = InvoiceData(
    invoice_number="INV-004",
    supplier_name="Test Supplier",
    subtotal=Decimal("100"),
    total=Decimal("100"),
    items=[
        InvoiceItem(
            description="Product A",
            quantity=Decimal("1"),
            amount=Decimal("80")
        )
    ]
)


tests = [
    ("Missing invoice number", invoice_1),
    ("Negative invoice total", invoice_2),
    ("Zero item quantity", invoice_3),
    ("Subtotal mismatch", invoice_4),
]


for test_name, invoice in tests:
    result = validate_invoice(invoice)

    print(f"\nTest: {test_name}")
    print("Status:", result["status"])
    print("Is Valid:", result["is_valid"])
    print("Errors:", result["errors"])
    print("Warnings:", result["warnings"])