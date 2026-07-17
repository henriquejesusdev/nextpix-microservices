from unittest.mock import Mock, patch

import jwt
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import Base, engine
from app.main import app

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


@patch("app.services.pix_service.httpx.post")
def test_send_and_history(mock_post):
    response = Mock(status_code=200)
    response.json.return_value = {"destination_user_id": "u2"}
    mock_post.return_value = response
    token = jwt.encode({"sub": "u1"}, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    headers = {"Authorization": f"Bearer {token}", "Idempotency-Key": "abc"}
    assert (
        client.post(
            "/pix", json={"destination_pix_key": "pix2", "amount": "25.00"}, headers=headers
        ).status_code
        == 201
    )
    history = client.get("/pix/history", headers={"Authorization": f"Bearer {token}"})
    assert history.status_code == 200 and len(history.json()) == 1
