
from fastapi import FastAPI

from app.api.invoices import router as invoices_router

app = FastAPI(
    title="AI Document Processing System",
    description="AI-powered invoice extraction and validation platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "AI Document Processing System is running",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "document-processing-api"
    }


app.include_router(invoices_router)
