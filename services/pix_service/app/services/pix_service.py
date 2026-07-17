from uuid import uuid4

import httpx
from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.pix_transaction import PixTransaction
from app.schemas.pix import PixCreate


class PixService:
    def send(self, db: Session, user_id: str, data: PixCreate, idempotency_key: str | None):
        key = idempotency_key or str(uuid4())
        existing = db.scalar(select(PixTransaction).where(PixTransaction.idempotency_key == key))
        if existing:
            return existing
        try:
            response = httpx.post(
                f"{settings.account_service_url}/internal/transfers",
                json={
                    "source_user_id": user_id,
                    "destination_pix_key": data.destination_pix_key,
                    "amount": str(data.amount),
                },
                headers={"X-Internal-Key": settings.internal_api_key},
                timeout=5,
            )
            if response.status_code >= 400:
                raise HTTPException(
                    response.status_code, response.json().get("detail", "Falha na transferência")
                )
            destination_user_id = response.json()["destination_user_id"]
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(503, "Account service indisponível")
        tx = PixTransaction(
            idempotency_key=key,
            source_user_id=user_id,
            destination_user_id=destination_user_id,
            destination_pix_key=data.destination_pix_key,
            amount=data.amount,
            description=data.description,
        )
        db.add(tx)
        db.commit()
        db.refresh(tx)
        return tx

    def history(self, db: Session, user_id: str):
        return list(
            db.scalars(
                select(PixTransaction)
                .where(
                    or_(
                        PixTransaction.source_user_id == user_id,
                        PixTransaction.destination_user_id == user_id,
                    )
                )
                .order_by(PixTransaction.created_at.desc())
            )
        )
