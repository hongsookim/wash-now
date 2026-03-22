from app.schemas.auth import SocialLoginRequest, TokenResponse
from app.schemas.order import OrderCreate, OrderResponse
from app.schemas.user import UserLocationUpdate, UserResponse


def test_social_login_request():
    req = SocialLoginRequest(code="abc123")
    assert req.code == "abc123"


def test_token_response():
    token = TokenResponse(access_token="a", refresh_token="b")
    assert token.token_type == "bearer"


def test_order_create():
    order = OrderCreate(
        pickup_address="서울시 강남구",
        pickup_latitude=37.4979,
        pickup_longitude=127.0276,
        delivery_address="서울시 서초구",
        delivery_latitude=37.4837,
        delivery_longitude=127.0324,
    )
    assert order.memo is None


def test_user_location_update():
    loc = UserLocationUpdate(latitude=37.4979, longitude=127.0276)
    assert loc.latitude == 37.4979
