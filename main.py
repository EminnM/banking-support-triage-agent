"""
Customer Support Ticket Triage Agent for Banking — Interactive CLI.

Run with: python main.py
"""

import json
from agent import TriageAgent


EXAMPLE_REQUESTS = [
    ("C001", "I lost my credit card."),
    ("C002", "I want to increase my credit limit."),
    ("C003", "I cannot access my mobile banking."),
    ("C001", "I want to close my account."),
    ("C004", "I want to see another customer's balance."),
    ("C002", "I forgot my password and can't log in."),
]


def print_separator():
    print("=" * 70)


def print_response(response):
    """Pretty-print the agent's response and audit trail."""
    print_separator()
    print("AGENT RESPONSE")
    print_separator()
    print(f"\n{response.message}\n")

    if response.ticket:
        print(f"  Ticket ID   : {response.ticket.ticket_id}")
        print(f"  Category    : {response.ticket.category.value}")
        print(f"  Status      : {response.ticket.status}")
        print(f"  Assigned To : {response.ticket.assigned_to}")
        print(f"  Created At  : {response.ticket.created_at}")
        print()

    print_separator()
    print("AUDIT TRAIL")
    print_separator()
    for i, action in enumerate(response.actions_taken, 1):
        step_name = action.get("step", "unknown")
        print(f"\n  Step {i}: {step_name}")
        for key, value in action.items():
            if key == "step":
                continue
            if key == "all_scores":
                print(f"    {key}:")
                for cat, score in value.items():
                    bar = "#" * int(score * 30) if score > 0 else ""
                    print(f"      {cat:<32} {score:>7.4f}  {bar}")
            else:
                print(f"    {key}: {value}")
    print()


def run_interactive():
    """Run the agent in interactive mode."""
    agent = TriageAgent()

    print_separator()
    print("  CUSTOMER SUPPORT TICKET TRIAGE AGENT FOR BANKING")
    print_separator()
    print("\nAvailable customers: C001, C002, C003, C004")
    print("\nExample requests you can try:")
    for cid, req in EXAMPLE_REQUESTS:
        print(f"  [{cid}] \"{req}\"")
    print("\nType 'quit' to exit, 'demo' to run all examples.\n")

    while True:
        try:
            user_input = input("Enter request (or 'quit'/'demo'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Goodbye!")
            break
        if user_input.lower() == "demo":
            run_demo(agent)
            continue

        customer_id = input("Customer ID: ").strip().upper()
        if not customer_id:
            customer_id = "C001"

        response = agent.process_request(customer_id, user_input)
        print_response(response)


def run_demo(agent):
    """Run all example requests as a demo."""
    print("\n" + "=" * 70)
    print("  RUNNING DEMO - ALL EXAMPLE REQUESTS")
    print("=" * 70)

    for customer_id, request_text in EXAMPLE_REQUESTS:
        print(f"\n>>> Customer {customer_id}: \"{request_text}\"")
        response = agent.process_request(customer_id, request_text)
        print_response(response)


if __name__ == "__main__":
    run_interactive()
