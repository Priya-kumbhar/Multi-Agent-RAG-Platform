from backend.decision.mock_laya import mock_laya

RELEVANCE_THRESHOLD = 0.3
# Start low (0.3) — tune upward if too many junk chunks pass through


def score_chunk_relevance(chunk_text: str, question: str) -> float:
    """Get a relevance score (0.0–1.0) for one chunk against the question."""
    try:
        from laya import DecisionModel  # type: ignore[import]
        model = DecisionModel()
        return float(model.score(chunk_text, question, type="relevance"))
    except ImportError:
        pass  # Laya not installed — fall through to mock
    return mock_laya.score_relevance(chunk_text, question)


def filter_relevant_chunks(
    chunks: list[dict],
    question: str,
    threshold: float = RELEVANCE_THRESHOLD,
) -> tuple[list[dict], list[dict]]:
    """
    Score every chunk and keep only those at or above the threshold.

    Returns:
        (kept_chunks, dropped_chunks)
        kept_chunks  → passed to the LLM
        dropped_chunks → logged for observability / debugging
    """
    kept: list[dict] = []
    dropped: list[dict] = []

    for chunk in chunks:
        score = score_chunk_relevance(chunk["text"], question)
        chunk["relevance_score"] = score  # attach score to the dict for logging

        if score >= threshold:
            kept.append(chunk)
        else:
            dropped.append(chunk)
            print(
                f"Dropped chunk {chunk.get('chunk_index', '?')} "
                f"— relevance score {score:.2f}"
            )

    print(f"Relevance gate: {len(kept)} kept, {len(dropped)} dropped")
    return kept, dropped

