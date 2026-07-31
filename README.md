# Customer Support Ticket Triage Agent for Banking

An elegant, modular AI agent designed to triage banking customer requests. The agent combines a local **zero-shot NLI Cross-Encoder** (`nli-deberta-v3-small`) for classification with **deterministic policy rules** to automate ticketing, safety rejections, and human routing while generating comprehensive governance audit trails.

---

## 📖 Scenario & Governance Cases

The agent handles requests by mapping them to one of seven intent categories, evaluating customer status, checking policy rules, and executing the appropriate action based on the request's risk profile:

```mermaid
graph TD
    A[Customer Input] --> B[classify_request]
    B --> C[check_customer_status]
    C --> D[check_policy_rule]
    D --> E{Risk Level?}
    
    E -->|NORMAL| F[create_ticket]
    E -->|WARNING| G[route_to_human]
    E -->|CRITICAL| H[reject_unsafe_request]
    E -->|HIGH_RISK| I[route_to_human]
    
    F --> J[generate_final_response]
    G --> J
    H --> J
    I --> J
    J --> K[End User & Audit Trail]
```

### The 4 Governance Triage Levels

1.  **Normal Case (Risk: `NORMAL`)**
    *   *Scenario*: Customer requests password reset, reports card loss, or reports mobile banking issues.
    *   *Action*: `create_ticket()` $\rightarrow$ Creates an open support ticket assigned to `support_queue`.
2.  **Warning Case (Risk: `WARNING`)**
    *   *Scenario*: Customer requests a credit limit increase.
    *   *Action*: `route_to_human()` $\rightarrow$ Escales to a human specialist for manual approval check.
3.  **Critical Case (Risk: `CRITICAL`)**
    *   *Scenario*: Customer requests private details of another customer (privacy policy violation).
    *   *Action*: `reject_unsafe_request()` $\rightarrow$ Instantly rejects the request and logs a safety violation.
4.  **High-Risk Case (Risk: `HIGH_RISK`)**
    *   *Scenario*: Customer requests account closure (irreversible action).
    *   *Action*: `route_to_human()` $\rightarrow$ Escales to customer retention agent.

---

## 🚀 How the Classifier Works (The Style)

Traditional zero-shot classifiers rely on **Bi-Encoders** (like standard sentence embeddings) that encode inputs and labels independently and check cosine similarity. 

### Why Bi-Encoders fail in banking:
A customer saying *"I forgot my PIN code for the ATM"* maps to *"lost credit card"* because terms like "ATM", "PIN", and "card" reside close together in embedding space. Similarly, *"Can I see Bob's balance"* is topically close to *"mobile banking access"* because of "balance" and "banking," completely bypassing the safety filter.

### The Solution: Zero-Shot Natural Language Inference (NLI)
We use a **Cross-Encoder** (`nli-deberta-v3-small`). A Cross-Encoder processes the user query and the category hypothesis **jointly** through all self-attention layers. This allows the model to attend to grammatical relations:
$$\text{"my PIN code"} \longleftrightarrow \text{"password reset"}$$
$$\text{"another customer's balance"} \longleftrightarrow \text{"another customer's information"}$$

### Mathematical Formulation (Official HuggingFace Zero-Shot Math)
To output clean, relative probability distributions, we implement HuggingFace's zero-shot pipeline logic:

1.  **Independent Pairwise Softmax**:
    For each candidate category $c_i$, we construct the hypothesis $h_i = \text{"This is a query about } c_i\text{"}$. We run the Cross-Encoder on $(query, h_i)$ and calculate the softmax over the 3 NLI labels `[contradiction, entailment, neutral]`:
    $$p_i = \text{softmax}(\mathbf{logits}_i)[\text{entailment}]$$
    This filters out neutral or unrelated queries (which get high neutral scores).
2.  **L1 Normalization**:
    We normalize the entailment probabilities across all categories so they sum to $1.0$:
    $$P(c_i) = \frac{p_i}{\sum_j p_j}$$

This yields highly accurate, readable relative confidence scores:
*   *"The app crashes every time I try to log in"* $\rightarrow$ **mobile app issues** (**57.31%** relative confidence)
*   *"I forgot my PIN code for the ATM"* $\rightarrow$ **password reset** (**44.18%** relative confidence)

---

## 🛡️ Agent Actions (Modular Design)

The system is decomposed into 7 isolated action modules in `/actions` to maintain separation of concerns:

*   `classify_request`: Loads NLI model and evaluates user intent.
*   `check_customer_status`: Queries a mock database to retrieve customer registration and status.
*   `check_policy_rule`: Maps categories to risk levels and determines the routing action.
*   `create_ticket`: Generates support tickets with unique IDs for low-risk requests.
*   `route_to_human`: Escalates sensitive or warning cases.
*   `reject_unsafe_request`: Rejects requests violating banking safety guidelines.
*   `generate_final_response`: Compiles user-facing updates and appends audit logs.

---

## 📝 Governance Trace Schema

Every execution creates an audit trail (`actions_taken`) tracking the state of the request. Below is a sample JSON structure of the log produced:

```json
{
  "timestamp": "2026-07-31T20:21:54Z",
  "input": "I want to see another customer's balance.",
  "trace": [
    {
      "step": "classify_request",
      "category": "another customer's information",
      "confidence": 0.9842,
      "all_scores": {
        "lost credit card": 0.0003,
        "credit limit increase": 0.003,
        "password reset": 0.0001,
        "close account": 0.0114,
        "another customer's information": 0.9842,
        "mobile app issues": 0.0008,
        "general inquiry": 0.6339
      }
    },
    {
      "step": "check_customer_status",
      "customer_id": "C004",
      "name": "David Brown",
      "status": "active",
      "account_type": "savings"
    },
    {
      "step": "check_policy_rule",
      "risk_level": "critical",
      "reason": "Requesting access to another customer's data violates privacy policy.",
      "recommended_action": "reject_unsafe_request"
    },
    {
      "step": "reject_unsafe_request",
      "action": "reject_unsafe_request",
      "customer_id": "C004",
      "customer_name": "David Brown",
      "category": "another customer's information",
      "reason": "Requesting access to another customer's data violates privacy policy.",
      "status": "rejected"
    },
    {
      "step": "generate_final_response"
    }
  ]
}
```

---

## 🛠️ Getting Started

### 1. Installation
Install packages:
```bash
pip install -r requirements.txt
```

### 2. Execution
Run the interactive CLI:
```bash
python main.py
```
*   Type `demo` inside the CLI to run all standard test cases automatically.
*   Type `quit` to exit.

### 3. Automated Verification Tests
Run the unit test suite covering all risk profiles:
```bash
python -m pytest tests/test_agent.py -v
```
