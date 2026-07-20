from decimal import Decimal

from app.core.database import Base, SessionLocal, engine
from app.services.account_service import AccountService


def setup_function():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def test_transfer_updates_balances():
    db = SessionLocal()
    svc = AccountService()
    svc.create(db, "u1", "pix1")
    svc.create(db, "u2", "pix2")
    svc.deposit(db, "u1", Decimal("100.00"))
    svc.transfer(db, "u1", "pix2", Decimal("35.50"))
    assert svc.get_by_user(db, "u1").balance == Decimal("64.50")
    assert svc.get_by_user(db, "u2").balance == Decimal("35.50")
    db.close()


def test_create_from_user_event_is_idempotent():
    db = SessionLocal()
    svc = AccountService()
    first = svc.create_from_user_event(db, "u1", "pix1")
    second = svc.create_from_user_event(db, "u1", "pix1")
    assert first.id == second.id
    db.close()
