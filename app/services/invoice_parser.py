import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from app.schemas.invoice import InvoiceData


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env file")


client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)


def parse_invoice_text(extracted_text: str) -> InvoiceData:

    if not extracted_text.strip():
        raise ValueError("No text was extracted from the document.")

    prompt = f"""
You are an invoice data extraction assistant.

Extract invoice information from the text below.

Rules:
1. Return valid JSON only.
2. Do not invent or guess information.
3. Use null for missing or unclear fields.
4. Dates must use YYYY-MM-DD format.
5. Monetary values must be numbers.
6. If item descriptions are unclear, do not guess them.
7. Return an empty list if no invoice items can be identified.

Required JSON structure:
{{
    "invoice_number": null,
    "supplier_name": null,
    "customer_name": null,
    "invoice_date": null,
    "due_date": null,
    "currency": null,
    "subtotal": null,
    "tax": null,
    "total": null,
    "balance_due": null,
    "items": []
}}

Invoice text:
{extracted_text}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.1
    )

    result = response.choices[0].message.content

    invoice_data = json.loads(result)

    return InvoiceData.model_validate(invoice_data)