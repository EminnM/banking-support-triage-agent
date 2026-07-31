"""
create_ticket — Create a mock support ticket.
"""

import uuid
from models import Customer, RequestCategory, Ticket


def create_ticket(
    customer: Customer,
    category: RequestCategory,
    description: str,
) -> Ticket:
    """Create a new support ticket for a normal-risk request.

    Args:
        customer: The customer who submitted the request.
        category: The classified category of the request.
        description: The original request text.

    Returns:
        A new Ticket with a unique ID and status "open".
    """
    ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
    return Ticket(
        ticket_id=ticket_id,
        category=category,
        customer=customer,
        description=description,
        status="open",
        assigned_to="support_queue",
    )
