from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_user
from app.schemas.pix import PixCreate, PixResponse
from app.services.pix_service import PixService

router = APIRouter()
service = PixService()


@router.post("/pix", response_model=PixResponse, status_code=201)
def send(
    data: PixCreate,
    user_id: str = Depends(current_user),
    db: Session = Depends(get_db),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    return service.send(db, user_id, data, idempotency_key)


@router.get("/pix/history", response_model=list[PixResponse])
def history(user_id: str = Depends(current_user), db: Session = Depends(get_db)):
    return service.history(db, user_id)
