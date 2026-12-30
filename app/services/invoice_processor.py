
from uuid import uuid4
from pathlib import Path

from app.services.document_extractor import extract_text_from_pdf
from app.services.invoice_parser import parse_invoice_text
from app.services.invoice_validator import validate_invoice
from app.database.invoice_repository import save_invoice


def process_invoice(
    file_path,
    original_filename,
    invoice_id=None
):
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Invoice file not found.")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported currently.")

    invoice_id = invoice_id or str(uuid4())

    # Step 1: Extract text
    extraction_result = extract_text_from_pdf(str(path))
    extracted_text = extraction_result["extracted_text"]

    if not extracted_text.strip():
        raise ValueError("No text could be extracted from invoice.")

    # Step 2: Parse invoice using AI
    invoice_data = parse_invoice_text(extracted_text)

    # Step 3: Validate invoice
    validation_result = validate_invoice(invoice_data)

    # Step 4: Save invoice or detect duplicate
    database_result = save_invoice(
        invoice_id=invoice_id,
        invoice_data=invoice_data,
        validation_result=validation_result,
        original_filename=original_filename,
        saved_filename=path.name,
        extracted_text=extracted_text
    )

    return {
        "status": database_result["status"],
        "invoice_id": database_result.get("invoice_id"),
        "invoice_number": invoice_data.invoice_number,
        "supplier_name": invoice_data.supplier_name,
        "total": str(invoice_data.total)
        if invoice_data.total is not None else None,
        "currency": invoice_data.currency,
        "validation": validation_result,
        "database": database_result
    }
