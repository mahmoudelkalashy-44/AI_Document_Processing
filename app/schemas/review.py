from typing import Literal, Optional

from pydantic import BaseModel, Field


class InvoiceReviewRequest(BaseModel):
    decision: Literal["approved", "rejected"]

    reviewer_name: str = Field(
        min_length=1,
        max_length=255
    )

    review_notes: Optional[str] = None