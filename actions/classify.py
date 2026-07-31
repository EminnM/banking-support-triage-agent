"""
classify_request — NLI Cross-Encoder based zero-shot classification.

Uses cross-encoder/nli-deberta-v3-small to evaluate the hypothesis
"This text is about {category}." for each category, returning the highest
entailment probability.
"""

from sentence_transformers import CrossEncoder
import numpy as np
from models import RequestCategory, ClassificationResult


class RequestClassifier:
    """Classifies customer requests using zero-shot NLI Cross-Encoder."""

    def __init__(self, model_name: str = "cross-encoder/nli-deberta-v3-small"):
        self.model = CrossEncoder(model_name)
        self.categories = list(RequestCategory)
        self.template = "This is a query about {}."
        # Index for the 'entailment' label in nli-deberta-v3-small
        self.entailment_idx = 1

    def classify_request(self, user_input: str) -> ClassificationResult:
        """Classify a customer request using zero-shot classification.

        Args:
            user_input: The raw customer request text.

        Returns:
            ClassificationResult with the best category and confidence.
        """
        # Construct hypothesis pairs
        pairs = [(user_input, self.template.format(cat.value)) for cat in self.categories]
        scores = self.model.predict(pairs)

        # Calculate independent softmax within each pair to get entailment probabilities
        entailment_probs = []
        for i, cat in enumerate(self.categories):
            logits = scores[i]
            exp_logits = np.exp(logits - np.max(logits))
            probs = exp_logits / np.sum(exp_logits)
            entailment_probs.append(probs[self.entailment_idx])

        entailment_probs = np.array(entailment_probs)
        sum_probs = np.sum(entailment_probs)
        
        # Apply L1 normalization across all categories so they sum to 1.0
        normalized_probs = entailment_probs / sum_probs if sum_probs > 0 else entailment_probs

        all_scores = {
            cat.value: round(float(normalized_probs[i]), 4)
            for i, cat in enumerate(self.categories)
        }

        best_category = max(self.categories, key=lambda c: all_scores[c.value])
        best_score = all_scores[best_category.value]

        return ClassificationResult(
            category=best_category,
            confidence=best_score,
            all_scores=all_scores,
        )
