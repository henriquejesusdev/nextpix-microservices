from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account


class AccountService:
    def create(self, db: Session, user_id: str, pix_key: str):
        if db.scalar(
            select(Account).where((Account.user_id == user_id) | (Account.pix_key == pix_key))
        ):
            raise HTTPException(409, "Conta já existe")
        account = Account(user_id=user_id, pix_key=pix_key)
        db.add(account)
        db.commit()
        db.refresh(account)
        return account

    def get_by_user(self, db: Session, user_id: str):
        account = db.scalar(select(Account).where(Account.user_id == user_id))
        if not account:
            raise HTTPException(404, "Conta não encontrada")
        return account

    def deposit(self, db: Session, user_id: str, amount: Decimal):
        account = self.get_by_user(db, user_id)
        account.balance += amount
        db.commit()
        db.refresh(account)
        return account

    def transfer(self, db: Session, source_user_id: str, destination_pix_key: str, amount: Decimal):
        source = db.scalar(
            select(Account).where(Account.user_id == source_user_id).with_for_update()
        )
        target = db.scalar(
            select(Account).where(Account.pix_key == destination_pix_key).with_for_update()
        )
        if not source or not target:
            raise HTTPException(404, "Conta de origem ou destino não encontrada")
        if source.id == target.id:
            raise HTTPException(400, "Não é possível transferir para a própria conta")
        if source.balance < amount:
            raise HTTPException(422, "Saldo insuficiente")
        source.balance -= amount
        target.balance += amount
        db.commit()
        return {"source_balance": str(source.balance), "destination_user_id": target.user_id}
