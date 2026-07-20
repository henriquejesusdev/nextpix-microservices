import logging
from uuid import uuid4

import httpx
from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.pix_transaction import PixTransaction
from app.observability.middleware import request_id_ctx
from app.schemas.pix import PixCreate

logger = logging.getLogger(__name__)


class PixService:
    def send(self, db: Session, user_id: str, data: PixCreate, idempotency_key: str | None):
        key = idempotency_key or str(uuid4())
        existing = db.scalar(select(PixTransaction).where(PixTransaction.idempotency_key == key))
        if existing:
            logger.info(
                "pix_idempotent_replay idempotency_key=%s transaction_id=%s",
                key,
                existing.id,
            )
            return existing
        try:
            logger.info(
                "pix_transfer_requested source_user_id=%s "
                "destination_pix_key=%s amount=%s idempotency_key=%s",
                user_id,
                data.destination_pix_key,
                data.amount,
                key,
            )
            response = httpx.post(
                f"{settings.account_service_url}/internal/transfers",
                json={
                    "source_user_id": user_id,
                    "destination_pix_key": data.destination_pix_key,
                    "amount": str(data.amount),
                },
                headers={
                    "X-Internal-Key": settings.internal_api_key,
                    "X-Request-Id": request_id_ctx.get(),
                },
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
        logger.info(
            "pix_transfer_created transaction_id=%s source_user_id=%s "
            "destination_user_id=%s amount=%s",
            tx.id,
            user_id,
            destination_user_id,
            data.amount,
        )
        return tx

    def history(self, db: Session, user_id: str):
        logger.info("pix_history_requested user_id=%s", user_id)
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
