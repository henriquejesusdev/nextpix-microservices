from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user, internal_key
from app.schemas.account import (
    AccountResponse,
    DepositRequest,
    InternalAccountCreate,
    TransferRequest,
)
from app.services.account_service import AccountService

router = APIRouter()
service = AccountService()


@router.post(
    "/internal/accounts",
    response_model=AccountResponse,
    status_code=201,
    dependencies=[Depends(internal_key)],
)
def create(data: InternalAccountCreate, db: Session = Depends(get_db)):
    return service.create(db, data.user_id, data.pix_key)


@router.post("/internal/transfers", dependencies=[Depends(internal_key)])
def transfer(data: TransferRequest, db: Session = Depends(get_db)):
    return service.transfer(db, data.source_user_id, data.destination_pix_key, data.amount)


@router.get("/accounts/me", response_model=AccountResponse)
def me(user_id: str = Depends(current_user), db: Session = Depends(get_db)):
    return service.get_by_user(db, user_id)


@router.post("/accounts/deposit", response_model=AccountResponse)
def deposit(
    data: DepositRequest, user_id: str = Depends(current_user), db: Session = Depends(get_db)
):
    return service.deposit(db, user_id, data.amount)
