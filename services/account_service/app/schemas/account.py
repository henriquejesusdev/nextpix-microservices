from decimal import Decimal

from pydantic import BaseModel, Field


class InternalAccountCreate(BaseModel):
    user_id: str
    pix_key: str


class DepositRequest(BaseModel):
    amount: Decimal = Field(gt=0, decimal_places=2)


class TransferRequest(BaseModel):
    source_user_id: str
    destination_pix_key: str
    amount: Decimal = Field(gt=0, decimal_places=2)


class AccountResponse(BaseModel):
    id: str
    user_id: str
    pix_key: str
    balance: Decimal
    model_config = {"from_attributes": True}
