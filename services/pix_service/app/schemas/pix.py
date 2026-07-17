from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class PixCreate(BaseModel):
    destination_pix_key: str = Field(min_length=3, max_length=180)
    amount: Decimal = Field(gt=0, decimal_places=2)
    description: str | None = Field(default=None, max_length=140)


class PixResponse(BaseModel):
    id: str
    source_user_id: str
    destination_user_id: str
    destination_pix_key: str
    amount: Decimal
    description: str | None
    status: str
    created_at: datetime
    model_config = {"from_attributes": True}
