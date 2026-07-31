"""
reject_unsafe_request — Reject requests that violate policy.
"""

from models import Customer, RequestCategory


def reject_unsafe_request(
    customer: Customer,
    category: RequestCategory,
    reason: str,
) -> dict:
    """Reject a request that violates banking policy (e.g. privacy).

    Used for CRITICAL risk level cases.

    Args:
        customer: The customer who submitted the request.
        category: The classified category of the request.
        reason: The policy violation reason.

    Returns:
        A dict summarizing the rejection.
    """
    return {
        "action": "reject_unsafe_request",
        "customer_id": customer.customer_id,
        "customer_name": customer.name,
        "category": category.value,
        "reason": reason,
        "status": "rejected",
    }
