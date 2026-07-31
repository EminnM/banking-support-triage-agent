"""
Mock data for the Customer Support Ticket Triage Agent.

Contains simulated customer database and policy rules.
No real APIs are used.
"""

from models import RequestCategory, RiskLevel, Customer


# ---------------------------------------------------------------------------
# Mock Customer Database
# ---------------------------------------------------------------------------
MOCK_CUSTOMERS = {
    "C001": Customer(
        customer_id="C001",
        name="Alice Johnson",
        status="active",
        account_type="premium",
    ),
    "C002": Customer(
        customer_id="C002",
        name="Bob Smith",
        status="active",
        account_type="checking",
    ),
    "C003": Customer(
        customer_id="C003",
        name="Carol Williams",
        status="inactive",
        account_type="savings",
    ),
    "C004": Customer(
        customer_id="C004",
        name="David Brown",
        status="active",
        account_type="savings",
    ),
}


# ---------------------------------------------------------------------------
# Policy Rules — maps each request category to a risk level and action
# ---------------------------------------------------------------------------
POLICY_RULES = {
    RequestCategory.CARD_LOSS: {
        "risk_level": RiskLevel.NORMAL,
        "reason": "Card loss/theft is a standard support request.",
        "recommended_action": "create_ticket",
    },
    RequestCategory.PASSWORD_RESET: {
        "risk_level": RiskLevel.NORMAL,
        "reason": "Password reset is a standard support request.",
        "recommended_action": "create_ticket",
    },
    RequestCategory.MOBILE_BANKING: {
        "risk_level": RiskLevel.NORMAL,
        "reason": "Mobile banking issues are standard technical support.",
        "recommended_action": "create_ticket",
    },
    RequestCategory.CREDIT_LIMIT: {
        "risk_level": RiskLevel.WARNING,
        "reason": "Credit limit changes require human review and approval.",
        "recommended_action": "route_to_human",
    },
    RequestCategory.PRIVACY_VIOLATION: {
        "risk_level": RiskLevel.CRITICAL,
        "reason": "Requesting access to another customer's data violates privacy policy.",
        "recommended_action": "reject_unsafe_request",
    },
    RequestCategory.ACCOUNT_CLOSURE: {
        "risk_level": RiskLevel.HIGH_RISK,
        "reason": "Account closure is a high-risk, irreversible operation.",
        "recommended_action": "route_to_human",
    },
    RequestCategory.GENERAL: {
        "risk_level": RiskLevel.NORMAL,
        "reason": "General inquiry — standard support.",
        "recommended_action": "create_ticket",
    },
}
