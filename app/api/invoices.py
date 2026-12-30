
from pathlib import Path
from uuid import uuid4
from io import BytesIO

import fitz
import httpx

from PIL import Image, UnidentifiedImageError

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Query
)
from starlette.concurrency import run_in_threadpool

from app.services.invoice_processor import process_invoice
from app.database.review_repository import (
    get_pending_invoices,
    submit_invoice_review
)
from app.schemas.review import InvoiceReviewRequest


router = APIRouter(prefix="/invoices", tags=["Invoices"])

UPLOAD_DIR = Path("storage/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 10 * 1024 * 1024

N8N_WEBHOOK_URL = (
    "http://localhost:5678/webhook/invoice-processed"
)


def validate_pdf(content: bytes) -> bool:
    try:
        document = fitz.open(stream=content, filetype="pdf")

        if document.page_count == 0:
            document.close()
            return False

        document.close()
        return True

    except Exception:
        return False


def validate_image(content: bytes) -> bool:
    try:
        with Image.open(BytesIO(content)) as image:
            if image.format not in {"PNG", "JPEG"}:
                return False

            image.verify()

        return True

    except (UnidentifiedImageError, OSError, ValueError):
        return False


async def notify_n8n(payload: dict) -> dict:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                N8N_WEBHOOK_URL,
                json=payload
            )

        if response.is_success:
            return {
                "status": "sent",
                "http_status_code": response.status_code
            }

        return {
            "status": "failed",
            "http_status_code": response.status_code
        }

    except Exception:
        return {
            "status": "failed",
            "message": "Could not connect to automation service."
        }


@router.get(
    "/pending",
    responses={
        500: {
            "description": "Failed to retrieve pending invoices."
        }
    }
)
async def list_pending_invoices(
    limit: int = Query(default=50, ge=1, le=100)
):
    try:
        result = await run_in_threadpool(
            get_pending_invoices,
            limit
        )

        return {
            "status": "success",
            **result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve pending invoices."
        )


@router.post(
    "/{invoice_id}/review",
    responses={
        404: {"description": "Invoice not found."},
        409: {"description": "Invoice has already been reviewed."},
        500: {"description": "Failed to submit invoice review."}
    }
)
async def review_invoice(
    invoice_id: str,
    review_data: InvoiceReviewRequest
):
    try:
        result = await run_in_threadpool(
            submit_invoice_review,
            invoice_id,
            review_data.decision,
            review_data.reviewer_name,
            review_data.review_notes
        )

        return {
            "status": "success",
            "message": "Invoice review submitted successfully.",
            "review": result
        }

    except Exception as error:
        error_code = getattr(error, "sqlstate", None)

        if error_code == "23503":
            raise HTTPException(
                status_code=404,
                detail="Invoice not found."
            )

        if error_code == "23505":
            raise HTTPException(
                status_code=409,
                detail="Invoice has already been reviewed."
            )

        raise HTTPException(
            status_code=500,
            detail="Failed to submit invoice review."
        )


@router.post(
    "/upload",
    responses={
        400: {"description": "Unsupported or invalid uploaded file."},
        413: {"description": "Uploaded file exceeds the maximum size."},
        500: {"description": "Invoice processing failed."}
    }
)
async def upload_invoice(file: UploadFile = File(...)):

    original_filename = file.filename or "unknown"
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload PDF, PNG, JPG or JPEG."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit."
        )

    if extension == ".pdf":
        if not validate_pdf(content):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file or corrupted document."
            )

    elif extension in {".png", ".jpg", ".jpeg"}:
        if not validate_image(content):
            raise HTTPException(
                status_code=400,
                detail="Invalid image file or corrupted image."
            )

    upload_id = str(uuid4())
    saved_filename = f"{upload_id}{extension}"
    file_path = UPLOAD_DIR / saved_filename

    file_path.write_bytes(content)

    if extension == ".pdf":

        try:
            processing_result = await run_in_threadpool(
                process_invoice,
                str(file_path),
                original_filename,
                upload_id
            )

        except Exception:
            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                pass

            raise HTTPException(
                status_code=500,
                detail="Invoice processing failed. Please try again later."
            )

        database_result = processing_result.get("database", {})

        invoice_id = (
            processing_result.get("invoice_id")
            or database_result.get("existing_invoice", {}).get("id")
        )

        webhook_result = await notify_n8n({
            "event": "invoice_processed",
            "upload_id": upload_id,
            "invoice_id": invoice_id,
            "original_filename": original_filename,
            "saved_filename": saved_filename,
            "file_size": len(content),
            "status": processing_result.get("status"),
            "processing": processing_result
        })

        return {
            "status": processing_result["status"],
            "message": "Invoice uploaded and processed successfully.",
            "upload_id": upload_id,
            "invoice_id": invoice_id,
            "original_filename": original_filename,
            "saved_filename": saved_filename,
            "file_size": len(content),
            "processing": processing_result,
            "automation": webhook_result
        }

    return {
        "status": "success",
        "message": "Image uploaded successfully. Processing is not enabled yet.",
        "upload_id": upload_id,
        "invoice_id": None,
        "original_filename": original_filename,
        "saved_filename": saved_filename,
        "file_size": len(content),
        "processing": {
            "status": "not_started"
        }
    }
