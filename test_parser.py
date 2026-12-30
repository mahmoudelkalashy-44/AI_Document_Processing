from app.services.document_extractor import extract_text_from_pdf
from app.services.invoice_parser import parse_invoice_text


file_path = (
    "storage/uploads/"
    "6d07f2fb-5880-421b-8759-289ef748952c.pdf"
)

print("Extracting text from invoice...")

extraction_result = extract_text_from_pdf(file_path)

print("Sending extracted text to Groq AI...")

invoice = parse_invoice_text(
    extraction_result["extracted_text"]
)

print("\nStructured Invoice Data:")
print(invoice.model_dump_json(indent=2))