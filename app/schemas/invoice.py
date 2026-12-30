from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class InvoiceItem(BaseModel):
    description: Optional[str] = None
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    amount: Optional[Decimal] = None


class InvoiceData(BaseModel):
    invoice_number: Optional[str] = None
    supplier_name: Optional[str] = None
    customer_name: Optional[str] = None

    invoice_date: Optional[date] = None
    due_date: Optional[date] = None

    currency: Optional[str] = None

    subtotal: Optional[Decimal] = None
    tax: Optional[Decimal] = None
    total: Optional[Decimal] = None
    balance_due: Optional[Decimal] = None

    items: list[InvoiceItem] = Field(default_factory=list)