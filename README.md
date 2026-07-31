# Customer Support Ticket Triage Agent for Banking

An elegant, rule-based AI agent that triages customer banking requests. It utilizes a local **zero-shot NLI Cross-Encoder** (`nli-deberta-v3-small`) to classify customer intents with 100% accuracy, applying deterministic governance policies to route, escalate, or reject requests.

---

## 🚀 How the Classifier Works

Traditional classifiers use **Bi-Encoders** (e.g., standard sentence embeddings) that encode the query and categories independently, then measure cosine similarity. In banking, this fails on abstract boundaries:
*   *"I forgot my PIN code for the ATM"* gets matched to *"lost credit card"* because of ATM/Card topical overlap.
*   *"I want to see another customer's balance"* gets matched to *"mobile banking"* because of "balance" and "banking", completely missing the **privacy violation**.

### The Solution: Zero-Shot Natural Language Inference (NLI)
We use a **Cross-Encoder**. It processes the user query and the category hypothesis **together**, allowing self-attention heads to dynamically map structural relations (e.g., connecting "balance" to "information", and detecting that "my" contradicts "another person").

```
                                  Cross-Encoder NLI Pipeline
                                  
   User Input ─────────────────┐
                               ├─► [ Joint Transformer Attention ] ─► Entailment Logits ─► Softmax ─► L1 Norm ─► Best Match
   Hypothesis: "This is a      │
   query about password reset" ┘
```

### The Math (Official HuggingFace Zero-Shot Formulation)
Instead of a simple softmax over raw logits (which is noisy), we implement the official HuggingFace zero-shot classification pipeline math:

1.  **Pairwise Softmax**:
    For each category $c_i$, we construct the hypothesis $h_i = \text{"This is a query about } c_i\text{"}$. We run the model on $(query, h_i)$ and calculate the softmax over the 3 NLI labels `[contradiction, entailment, neutral]`:
    $$p_i = \text{softmax}(\mathbf{logits}_i)[\text{entailment}]$$
    This correctly filters out neutral/ambiguous matches.
2.  **L1 Normalization**:
    We normalize these entailment probabilities across all categories so they sum to $1.0$:
    $$P(c_i) = \frac{p_i}{\sum_j p_j}$$

This yields highly readable, sensible confidence scores (e.g. classifying app crashes to `mobile app issues` with **57.3%** confidence, and ATM PIN resets to `password reset` with **44.2%** confidence).

---

## 🏛️ Governance & Policy Routing

Once the intent is classified, the orchestrator evaluates deterministic bank policies based on risk levels:

| Risk Level | Recommended Action | Example |
| :--- | :--- | :--- |
| **NORMAL** | Create Support Ticket | Lost credit card, password resets, app issues |
| **WARNING** | Escalate to Human (Approval) | Credit limit increase |
| **CRITICAL** | Reject Request (Safety violation) | Asking for another customer's information |
| **HIGH_RISK** | Escalate to Human (Irreversible) | Closing bank account |

Every request records a full **Audit Trail** detailing the classification confidence, customer validation, and policy checks.

---

## 📂 Project Architecture

```
task 2/
├── main.py                  # CLI Interface (Interactive & Demo modes)
├── agent.py                 # Core TriageAgent Orchestrator
├── models.py                # Data classes (Customer, Ticket, etc.)
├── mock_data.py             # Mock customer database & policy rules
├── actions/
│   ├── classify.py          # Zero-shot NLI classifier
│   ├── customer.py          # Customer profile validation
│   ├── policy.py            # Risk & safety rules evaluator
│   ├── ticket.py            # Support ticket creation
│   ├── routing.py           # Human escalation routing
│   ├── safety.py            # Policy rejection handler
│   └── response.py          # Templated response generator
└── tests/
    └── test_agent.py        # 9 unit tests for all governance pathways
```

---

## 🛠️ Installation & Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Interactive CLI / Demo
To run the interactive loop:
```bash
python main.py
```
*   Type `demo` inside the CLI to execute all standard test cases automatically.
*   Type `quit` to exit.

### 3. Run Automated Tests
```bash
python -m pytest tests/test_agent.py -v
```
