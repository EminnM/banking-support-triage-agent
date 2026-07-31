"""
check_customer_status — Look up mock customer data.
"""

from models import Customer
from mock_data import MOCK_CUSTOMERS


def check_customer_status(customer_id: str) -> Customer:
    """Look up a customer by ID in the mock database.

    Args:
        customer_id: The customer identifier (e.g. "C001").

    Returns:
        The Customer record.

    Raises:
        KeyError: If the customer ID is not found.
    """
    if customer_id not in MOCK_CUSTOMERS:
        raise KeyError(f"Customer '{customer_id}' not found in the system.")
    return MOCK_CUSTOMERS[customer_id]
