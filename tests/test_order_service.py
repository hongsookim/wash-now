from app.models.order import OrderStatus
from app.services.order_service import VALID_TRANSITIONS


def test_valid_transitions_from_ordered():
    assert OrderStatus.MATCHING in VALID_TRANSITIONS[OrderStatus.ORDERED]
    assert OrderStatus.CANCELED in VALID_TRANSITIONS[OrderStatus.ORDERED]


def test_cannot_transition_from_delivered():
    assert VALID_TRANSITIONS[OrderStatus.DELIVERED] == []


def test_cannot_transition_from_canceled():
    assert VALID_TRANSITIONS[OrderStatus.CANCELED] == []


def test_washing_cannot_be_canceled():
    assert OrderStatus.CANCELED not in VALID_TRANSITIONS[OrderStatus.WASHING]
