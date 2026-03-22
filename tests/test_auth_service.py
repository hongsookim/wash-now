from app.core.security import create_refresh_token, decode_token
from app.schemas.auth import TokenResponse


def test_token_response_structure():
    token = TokenResponse(access_token="a", refresh_token="b")
    assert token.token_type == "bearer"
    assert token.access_token == "a"


def test_refresh_token_has_correct_type():
    token = create_refresh_token({"sub": "user-123"})
    payload = decode_token(token)
    assert payload["type"] == "refresh"
