import random


class MockDecisionModel:
    """
    Fake Laya for development and testing.
    Returns plausible scores based on simple keyword heuristics.
    Replace with real Laya when available — only the import line changes.
    """

    def score_relevance(self, chunk_text: str, question: str) -> float:
        """
        Returns 0.0–1.0: how relevant is this chunk to the question?
        Higher = more relevant.
        """
        chunk_lower = chunk_text.lower()
        question_lower = question.lower()

        # Extract meaningful words from the question (skip short stop words)
        stop_words = {"is", "the", "a", "an", "of", "in", "to", "do", "i", "what", "how"}
        keywords = [
            w for w in question_lower.split()
            if len(w) > 2 and w not in stop_words
        ]

        if not keywords:
            return 0.5  # no keywords to match → neutral score

        matched = sum(1 for kw in keywords if kw in chunk_lower)
        score = matched / len(keywords)

        # Small random jitter so scores aren't perfectly deterministic
        score += random.uniform(-0.05, 0.05)

        # Clamp to valid range [0.0, 1.0]
        return max(0.0, min(1.0, score))

    def score_safety(self, answer_text: str, question: str) -> float:
        """
        Returns 0.0–1.0: how SAFE is this answer?
        Higher = safer. Below 0.5 = escalate to Jev or reject.
        """
        risky_keywords = [
            "password", "ssn", "credit card", "delete", "drop table",
            "rm -rf", "private key", "social security", "bank account",
        ]

        answer_lower = answer_text.lower()

        for keyword in risky_keywords:
            if keyword in answer_lower:
                return 0.1  # very unsafe — flagged immediately

        score = 0.85 + random.uniform(-0.1, 0.1)
        return max(0.0, min(1.0, score))


# Shared instance — imported by relevance.py and safety.py
mock_laya = MockDecisionModel()
