from app.core.security import create_access_token, create_refresh_token, decode_token


def test_create_and_decode_access_token():
    data = {"sub": "test-user-id"}
    token = create_access_token(data)
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "test-user-id"
    assert payload["type"] == "access"


def test_create_and_decode_refresh_token():
    data = {"sub": "test-user-id"}
    token = create_refresh_token(data)
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "test-user-id"
    assert payload["type"] == "refresh"


def test_decode_invalid_token():
    payload = decode_token("invalid-token")
    assert payload is None
