import uuid


async def notify_crew_new_order(crew_id: uuid.UUID, order_id: uuid.UUID) -> None:
    """Send push notification to crew about new matching request.

    TODO (Phase 2): Integrate FCM push notifications.
    Currently logs the notification for development.
    """
    print(f"[NOTIFY] Crew {crew_id}: New order {order_id} available for matching")


async def notify_customer_status(
    customer_id: uuid.UUID, order_id: uuid.UUID, status: str
) -> None:
    """Send push notification to customer about order status change.

    TODO (Phase 2): Integrate FCM push notifications.
    """
    print(f"[NOTIFY] Customer {customer_id}: Order {order_id} status → {status}")
