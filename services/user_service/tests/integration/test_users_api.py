from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from app.core.database import Base, engine
from app.main import app

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


@patch("app.services.user_service.httpx.Client")
def test_register_and_login(client_cls):
    response_mock = Mock()
    response_mock.raise_for_status.return_value = None
    client_cls.return_value.__enter__.return_value.post.return_value = response_mock
    payload = {
        "name": "Ana",
        "email": "ana@example.com",
        "password": "Senha@123",
        "pix_key": "ana@example.com",
    }
    assert client.post("/users", json=payload).status_code == 201
    login = client.post(
        "/auth/login", json={"email": payload["email"], "password": payload["password"]}
    )
    assert login.status_code == 200 and login.json()["access_token"]
