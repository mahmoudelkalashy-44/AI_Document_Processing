
from uuid import uuid4

from app.services.document_extractor import extract_text_from_pdf
from app.services.invoice_parser import parse_invoice_text
from app.services.invoice_validator import validate_invoice
from app.database.invoice_repository import save_invoice


PDF_PATH = (
    "storage/uploads/"
    "6d07f2fb-5880-421b-8759-289ef748952c.pdf"
)

INVOICE_ID = "6d07f2fb-5880-421b-8759-289ef748952c"


def main():

    print("Step 1: Extracting PDF text...")

    extraction_result = extract_text_from_pdf(PDF_PATH)

    extracted_text = extraction_result["extracted_text"]

    if not extracted_text.strip():
        raise ValueError("No text extracted from PDF.")

    print("Text extraction completed.")

    print("\nStep 2: Parsing invoice with AI...")

    invoice_data = parse_invoice_text(extracted_text)

    print("Invoice parsing completed.")
    print(invoice_data.model_dump_json(indent=2))

    print("\nStep 3: Validating invoice...")

    validation_result = validate_invoice(invoice_data)

    print("Validation result:")
    print(validation_result)

    print("\nStep 4: Saving invoice to PostgreSQL...")

    result = save_invoice(
        invoice_id=INVOICE_ID,
        invoice_data=invoice_data,
        validation_result=validation_result,
        original_filename="تحميل ملف PDF.pdf",
        saved_filename="6d07f2fb-5880-421b-8759-289ef748952c.pdf",
        extracted_text=extracted_text
    )

    print("\nDatabase save result:")
    print(result)

    print("\nInvoice processing completed successfully.")


if __name__ == "__main__":
    main()
