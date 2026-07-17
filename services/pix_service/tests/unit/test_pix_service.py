from decimal import Decimal
from unittest.mock import Mock, patch

from app.core.database import Base, SessionLocal, engine
from app.schemas.pix import PixCreate
from app.services.pix_service import PixService


def setup_function():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


@patch("app.services.pix_service.httpx.post")
def test_idempotency(mock_post):
    response = Mock(status_code=200)
    response.json.return_value = {"destination_user_id": "u2"}
    mock_post.return_value = response
    db = SessionLocal()
    svc = PixService()
    data = PixCreate(destination_pix_key="pix2", amount=Decimal("10.00"))
    first = svc.send(db, "u1", data, "same-key")
    second = svc.send(db, "u1", data, "same-key")
    assert first.id == second.id and mock_post.call_count == 1
    db.close()
