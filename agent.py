"""
TriageAgent — Core orchestrator for the Customer Support Ticket Triage Agent.

Runs the full pipeline:
    classify → check customer → check policy → act → respond
"""

from models import RiskLevel, Customer, AgentResponse
from actions.classify import RequestClassifier
from actions.customer import check_customer_status
from actions.policy import check_policy_rule
from actions.ticket import create_ticket
from actions.routing import route_to_human
from actions.safety import reject_unsafe_request
from actions.response import generate_final_response


class TriageAgent:
    """Orchestrates the customer support triage pipeline.

    The classifier is initialized once (loading the embedding model)
    and reused across all requests.
    """

    def __init__(self):
        print("Loading embedding model...")
        self.classifier = RequestClassifier()
        print("Agent ready.\n")

    def process_request(
        self, customer_id: str, user_input: str
    ) -> AgentResponse:
        """Process a customer support request through the full pipeline.

        Args:
            customer_id: The customer's identifier.
            user_input: The raw request text from the customer.

        Returns:
            AgentResponse with the outcome and audit trail.
        """
        actions_taken = []

        # Step 1: Classify the request
        classification = self.classifier.classify_request(user_input)
        actions_taken.append({
            "step": "classify_request",
            "category": classification.category.value,
            "confidence": classification.confidence,
            "all_scores": classification.all_scores,
        })

        # Step 2: Check customer status
        try:
            customer = check_customer_status(customer_id)
            actions_taken.append({
                "step": "check_customer_status",
                "customer_id": customer.customer_id,
                "name": customer.name,
                "status": customer.status,
                "account_type": customer.account_type,
            })
        except KeyError as e:
            actions_taken.append({
                "step": "check_customer_status",
                "error": str(e),
            })
            return AgentResponse(
                message=f"Error: Customer '{customer_id}' not found in our system.",
                ticket=None,
                actions_taken=actions_taken,
            )

        # Step 3: Check policy rules
        policy_result = check_policy_rule(classification.category)
        actions_taken.append({
            "step": "check_policy_rule",
            "risk_level": policy_result.risk_level.value,
            "reason": policy_result.reason,
            "recommended_action": policy_result.recommended_action,
        })

        # Step 4: Execute the appropriate action based on risk level
        ticket = None

        if policy_result.risk_level == RiskLevel.NORMAL:
            ticket = create_ticket(customer, classification.category, user_input)
            actions_taken.append({
                "step": "create_ticket",
                "ticket_id": ticket.ticket_id,
                "status": ticket.status,
            })

        elif policy_result.risk_level == RiskLevel.WARNING:
            escalation = route_to_human(
                customer, classification.category, policy_result.reason
            )
            actions_taken.append({
                "step": "route_to_human",
                **escalation,
            })

        elif policy_result.risk_level == RiskLevel.CRITICAL:
            rejection = reject_unsafe_request(
                customer, classification.category, policy_result.reason
            )
            actions_taken.append({
                "step": "reject_unsafe_request",
                **rejection,
            })

        elif policy_result.risk_level == RiskLevel.HIGH_RISK:
            escalation = route_to_human(
                customer, classification.category, policy_result.reason
            )
            actions_taken.append({
                "step": "route_to_human",
                **escalation,
            })

        # Step 5: Generate the final response
        response = generate_final_response(actions_taken, policy_result, ticket)
        actions_taken.append({"step": "generate_final_response"})

        return response
