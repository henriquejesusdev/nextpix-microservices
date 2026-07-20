import jwt

from app.core.config import settings
from app.core.security import create_token, hash_password, verify_password


def test_password_hash():
    hashed = hash_password("Senha@123")
    assert hashed != "Senha@123"
    assert verify_password("Senha@123", hashed)


def test_token_contains_role():
    token = create_token("u1", "u1@example.com", "ADMIN")
    decoded = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    assert decoded["role"] == "ADMIN"
