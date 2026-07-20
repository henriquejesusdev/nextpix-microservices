import logging

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_token, hash_password, verify_password
from app.messaging.rabbit import publish_user_created
from app.models.user import User
from app.schemas.user import LoginRequest, UserCreate

logger = logging.getLogger(__name__)


class UserService:
    def create(self, db: Session, data: UserCreate, role: str = "USER") -> User:
        if db.scalar(
            select(User).where((User.email == data.email) | (User.pix_key == data.pix_key))
        ):
            raise HTTPException(409, "E-mail ou chave PIX ja cadastrados")
        user = User(
            name=data.name,
            email=data.email,
            pix_key=data.pix_key,
            password_hash=hash_password(data.password),
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        try:
            publish_user_created(user.id, user.pix_key)
        except Exception:
            db.delete(user)
            db.commit()
            raise HTTPException(503, "Nao foi possivel criar a conta bancaria")
        logger.info("user_registered user_id=%s email=%s role=%s", user.id, user.email, user.role)
        return user

    def login(self, db: Session, data: LoginRequest) -> str:
        user = db.scalar(select(User).where(User.email == data.email))
        if not user or not verify_password(data.password, user.password_hash):
            logger.warning("login_failed email=%s", data.email)
            raise HTTPException(401, "Credenciais invalidas")
        logger.info("login_succeeded user_id=%s email=%s role=%s", user.id, user.email, user.role)
        return create_token(user.id, user.email, user.role)

    def list_users(self, db: Session) -> list[User]:
        logger.info("users_listed")
        return list(db.scalars(select(User).order_by(User.created_at.desc())))
