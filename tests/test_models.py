from app.models import Order, OrderLog, User
from app.models.order import OrderStatus
from app.models.user import UserRole, UserStatus


def test_user_model_exists():
    assert User.__tablename__ == "users"


def test_order_model_exists():
    assert Order.__tablename__ == "orders"


def test_order_log_model_exists():
    assert OrderLog.__tablename__ == "order_logs"


def test_user_role_enum():
    assert UserRole.CUSTOMER == "customer"
    assert UserRole.CREW == "crew"


def test_order_status_enum():
    assert OrderStatus.ORDERED == "ordered"
    assert OrderStatus.DELIVERED == "delivered"
    assert OrderStatus.CANCELED == "canceled"
