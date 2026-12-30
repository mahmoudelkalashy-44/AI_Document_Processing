from app.services.document_extractor import extract_text_from_pdf
from app.services.invoice_parser import parse_invoice_text
from app.services.invoice_validator import validate_invoice


file_path = (
    "storage/uploads/"
    "6d07f2fb-5880-421b-8759-289ef748952c.pdf"
)

print("Extracting invoice text...")

extraction_result = extract_text_from_pdf(file_path)

print("Parsing invoice with AI...")

invoice = parse_invoice_text(
    extraction_result["extracted_text"]
)

print("Validating invoice...")

validation_result = validate_invoice(invoice)

print("\nValidation Result:")
print(validation_result)