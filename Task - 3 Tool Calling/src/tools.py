
from database import get_order_from_db


# Mock CRM customer records
CUSTOMERS = {
    1: {
        "customer_id": 1,
        "name": "John",
        "plan": "Basic"
    },
    2: {
        "customer_id": 2,
        "name": "Sarah",
        "plan": "Premium"
    },
    3: {
        "customer_id": 3,
        "name": "David",
        "plan": "Standard"
    }
}


def get_customer(customer_id: int) -> dict:
    """Retrieve customer details using customer ID."""

    customer = CUSTOMERS.get(customer_id)

    if customer is None:
        return {"error": f"Customer {customer_id} not found"}

    return customer


def get_order_status(order_id: int) -> dict:
    """Retrieve order status using order ID."""

    order = get_order_from_db(order_id)

    if order is None:
        return {"error": f"Order {order_id} not found"}

    return order
