"""
route_to_human — Escalate a request to a human agent.
"""

from models import Customer, RequestCategory


def route_to_human(
    customer: Customer,
    category: RequestCategory,
    reason: str,
) -> dict:
    """Simulate routing a request to a human agent for review.

    Used for WARNING (requires approval) and HIGH_RISK (irreversible) cases.

    Args:
        customer: The customer who submitted the request.
        category: The classified category of the request.
        reason: Why the request is being escalated.

    Returns:
        A dict summarizing the escalation.
    """
    return {
        "action": "route_to_human",
        "customer_id": customer.customer_id,
        "customer_name": customer.name,
        "category": category.value,
        "reason": reason,
        "assigned_to": "human_agent",
        "status": "escalated",
    }
