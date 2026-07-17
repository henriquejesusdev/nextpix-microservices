from app.core.security import hash_password, verify_password


def test_password_hash():
    hashed = hash_password("Senha@123")
    assert hashed != "Senha@123"
    assert verify_password("Senha@123", hashed)
