from app.services.document_extractor import extract_text_from_pdf

file_path = (
    "storage/uploads/"
    "6d07f2fb-5880-421b-8759-289ef748952c.pdf"
)

result = extract_text_from_pdf(file_path)

print("Filename:", result["filename"])
print("Total Pages:", result["total_pages"])
print("Has Text:", result["has_text"])

print("\nExtracted Text:")
print(result["extracted_text"])