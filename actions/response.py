"""
generate_final_response — Compose the customer-facing response.
"""

from typing import Optional
from models import (
    RiskLevel,
    PolicyResult,
    Ticket,
    AgentResponse,
)


def generate_final_response(
    actions_taken: list,
    policy_result: PolicyResult,
    ticket: Optional[Ticket] = None,
) -> AgentResponse:
    """Generate a customer-facing response summarizing what happened.

    Args:
        actions_taken: Audit trail of steps the agent took.
        policy_result: The policy evaluation result.
        ticket: The support ticket, if one was created.

    Returns:
        AgentResponse with a human-readable message.
    """
    risk = policy_result.risk_level

    if risk == RiskLevel.NORMAL:
        message = (
            f"Your request has been received and a support ticket has been created. "
            f"Ticket ID: {ticket.ticket_id}. "
            f"Our team will assist you shortly."
        )
    elif risk == RiskLevel.WARNING:
        message = (
            f"Your request requires additional review and human approval. "
            f"It has been escalated to a specialist. "
            f"Reason: {policy_result.reason} "
            f"You will be contacted once a decision is made."
        )
    elif risk == RiskLevel.CRITICAL:
        message = (
            f"Your request has been denied. "
            f"Reason: {policy_result.reason} "
            f"This action is not permitted under our banking policy. "
            f"If you believe this is an error, please visit your nearest branch."
        )
    elif risk == RiskLevel.HIGH_RISK:
        message = (
            f"Your request involves a high-risk operation and has been routed "
            f"to a human agent for careful review. "
            f"Reason: {policy_result.reason} "
            f"A representative will contact you to proceed."
        )
    else:
        message = "Your request has been noted. Our team will follow up."

    return AgentResponse(
        message=message,
        ticket=ticket,
        actions_taken=actions_taken,
    )
