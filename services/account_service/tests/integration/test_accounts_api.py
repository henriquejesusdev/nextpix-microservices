import jwt
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import Base, engine
from app.main import app

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def test_create_deposit_and_query():
    headers = {"X-Internal-Key": settings.internal_api_key}
    assert (
        client.post(
            "/internal/accounts", json={"user_id": "u1", "pix_key": "pix1"}, headers=headers
        ).status_code
        == 201
    )
    token = jwt.encode({"sub": "u1"}, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    auth = {"Authorization": f"Bearer {token}"}
    assert (
        client.post("/accounts/deposit", json={"amount": "50.00"}, headers=auth).status_code == 200
    )
    assert client.get("/accounts/me", headers=auth).json()["balance"] == "50.00"
