from unittest.mock import patch

import jwt
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import Base, engine
from app.main import app

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


@patch("app.services.user_service.publish_user_created")
def test_register_and_login(publish):
    payload = {
        "name": "Ana",
        "email": "ana@example.com",
        "password": "Senha@123",
        "pix_key": "ana@example.com",
    }
    assert client.post("/users", json=payload).status_code == 201
    publish.assert_called_once()
    login = client.post(
        "/auth/login", json={"email": payload["email"], "password": payload["password"]}
    )
    token = login.json()["access_token"]
    decoded = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    assert login.status_code == 200
    assert decoded["role"] == "USER"


@patch("app.services.user_service.publish_user_created")
def test_create_admin_and_list_users_requires_admin(publish):
    payload = {
        "name": "Admin",
        "email": "admin@example.com",
        "password": "Senha@123",
        "pix_key": "admin@example.com",
    }
    response = client.post(
        "/users/admin",
        json=payload,
        headers={"X-Internal-Key": settings.internal_api_key},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "ADMIN"
    publish.assert_called_once()

    user_token = jwt.encode(
        {"sub": "u1", "email": "u1@example.com", "role": "USER"},
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    user_list = client.get("/users", headers={"Authorization": f"Bearer {user_token}"})
    assert user_list.status_code == 403

    admin_token = client.post(
        "/auth/login", json={"email": payload["email"], "password": payload["password"]}
    ).json()["access_token"]
    listed = client.get("/users", headers={"Authorization": f"Bearer {admin_token}"})
    assert listed.status_code == 200
    assert listed.json()[0]["role"] == "ADMIN"
