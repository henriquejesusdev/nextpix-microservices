import httpx
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_token, hash_password, verify_password
from app.models.user import User
from app.schemas.user import LoginRequest, UserCreate


class UserService:
    def create(self, db: Session, data: UserCreate) -> User:
        if db.scalar(
            select(User).where((User.email == data.email) | (User.pix_key == data.pix_key))
        ):
            raise HTTPException(409, "E-mail ou chave PIX já cadastrados")
        user = User(
            name=data.name,
            email=data.email,
            pix_key=data.pix_key,
            password_hash=hash_password(data.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        try:
            with httpx.Client(timeout=5) as client:
                response = client.post(
                    f"{settings.account_service_url}/internal/accounts",
                    json={"user_id": user.id, "pix_key": user.pix_key},
                    headers={"X-Internal-Key": settings.internal_api_key},
                )
                response.raise_for_status()
        except Exception:
            db.delete(user)
            db.commit()
            raise HTTPException(503, "Não foi possível criar a conta bancária")
        return user

    def login(self, db: Session, data: LoginRequest) -> str:
        user = db.scalar(select(User).where(User.email == data.email))
        if not user or not verify_password(data.password, user.password_hash):
            raise HTTPException(401, "Credenciais inválidas")
        return create_token(user.id, user.email)
