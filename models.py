"""
Data models for the Customer Support Ticket Triage Agent.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


class RequestCategory(Enum):
    """Categories of customer support requests.

    The enum value is the human-readable label used as the
    reference for NLI zero-shot classification.
    """
    CARD_LOSS = "lost credit card"
    CREDIT_LIMIT = "credit limit increase"
    PASSWORD_RESET = "password reset"
    ACCOUNT_CLOSURE = "close account"
    PRIVACY_VIOLATION = "another customer's information"
    MOBILE_BANKING = "mobile app issues"
    GENERAL = "general inquiry"


class RiskLevel(Enum):
    """Risk levels for governance routing."""
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"
    HIGH_RISK = "high_risk"


@dataclass
class Customer:
    """Mock customer record."""
    customer_id: str
    name: str
    status: str  # "active" or "inactive"
    account_type: str  # "savings", "checking", "premium"


@dataclass
class ClassificationResult:
    """Result of the embedding-based classification."""
    category: RequestCategory
    confidence: float  # cosine similarity score of the best match
    all_scores: dict  # {category_name: score} for transparency


@dataclass
class PolicyResult:
    """Result of the policy rule check."""
    risk_level: RiskLevel
    reason: str
    recommended_action: str


@dataclass
class Ticket:
    """A support ticket created by the agent."""
    ticket_id: str
    category: RequestCategory
    customer: Customer
    description: str
    status: str  # "open", "escalated", "rejected"
    assigned_to: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class AgentResponse:
    """Final response returned to the customer."""
    message: str
    ticket: Optional[Ticket]
    actions_taken: list  # audit trail of steps
