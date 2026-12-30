from pathlib import Path

import pymupdf
from rapidocr import RapidOCR


ocr_engine = RapidOCR()


def extract_text_from_pdf(file_path: str) -> dict:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("PDF file not found.")

    document = pymupdf.open(path)

    try:
        extracted_pages = []
        extraction_methods = set()

        for page_number, page in enumerate(document, start=1):

            page_text = page.get_text("text").strip()

            if page_text:
                extraction_methods.add("pymupdf")

            else:
                pixmap = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False
                )

                image_bytes = pixmap.tobytes("png")

                ocr_result = ocr_engine(image_bytes)

                recognized_lines = (
                    ocr_result.txts
                    if ocr_result and ocr_result.txts
                    else []
                )

                page_text = "\n".join(recognized_lines)
                extraction_methods.add("rapidocr")

            extracted_pages.append({
                "page_number": page_number,
                "text": page_text
            })

        full_text = "\n\n".join(
            page["text"] for page in extracted_pages
        )

        if len(extraction_methods) == 1:
            extraction_method = next(iter(extraction_methods))
        else:
            extraction_method = "mixed"

        return {
            "filename": path.name,
            "total_pages": document.page_count,
            "extracted_text": full_text,
            "pages": extracted_pages,
            "has_text": bool(full_text.strip()),
            "extraction_method": extraction_method
        }

    finally:
        document.close()