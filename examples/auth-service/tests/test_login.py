from authpkg.login import login
from authpkg.tokens import verify_token


def test_login_mints_a_verifiable_token():
    token = login("ada", "correct")
    assert token is not None
    assert verify_token(token)


def test_wrong_password_is_none():
    assert login("ada", "wrong") is None
