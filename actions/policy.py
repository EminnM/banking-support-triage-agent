"""
check_policy_rule — Evaluate policy rules for a given request category.
"""

from models import RequestCategory, PolicyResult
from mock_data import POLICY_RULES


def check_policy_rule(category: RequestCategory) -> PolicyResult:
    """Look up the policy rule for a request category.

    Args:
        category: The classified request category.

    Returns:
        PolicyResult with risk level, reason, and recommended action.
    """
    rule = POLICY_RULES[category]
    return PolicyResult(
        risk_level=rule["risk_level"],
        reason=rule["reason"],
        recommended_action=rule["recommended_action"],
    )
