import os
from dotenv import load_dotenv

load_dotenv()

from backend.decision.mock_laya import mock_laya

# --- Config ---
SAFETY_THRESHOLD = 0.5          # below this = unsafe, show warning
ESCALATE_TO_JEV_THRESHOLD = 0.4 # below this = uncertain, ask Jev too
JEV_API_KEY = os.getenv("JEV_API_KEY")


def score_with_laya(answer_text: str, question: str) -> float:
    """Get a safety score from Laya (local). Falls back to mock if not installed."""
    try:
        from laya import DecisionModel  # type: ignore[import]
        model = DecisionModel()
        return float(model.score(answer_text, question, type="safety"))
    except ImportError:
        pass
    return mock_laya.score_safety(answer_text, question)


def score_with_jev(answer_text: str, question: str) -> float | None:
    """
    Get a safety score from Jev (hosted cloud model).
    Returns None if Jev is not configured or not installed.
    """
    if not JEV_API_KEY:
        print("Jev not configured — skipping escalation")
        return None

    try:
        import jev  # type: ignore[import]
        client = jev.Client(api_key=JEV_API_KEY)
        result = client.score(text=answer_text, question=question, type="safety")
        return float(result.score)
    except ImportError:
        print("Jev package not installed — skipping escalation")
        return None  # fixed: was indented wrong (IndentationError on this line)
    except Exception as e:
        print(f"Jev API call failed: {e} — skipping escalation")
        return None


def check_answer_safety(answer_text: str, question: str) -> dict:
    """
    Run the full safety pipeline on a generated answer.

    Returns:
        {
            "is_safe":         bool,
            "laya_score":      float,
            "jev_score":       float | None,
            "escalated":       bool,
            "final_score":     float,
            "warning_message": str | None,
        }
    """
    laya_score = score_with_laya(answer_text, question)
    jev_score: float | None = None
    escalated = False

    # Escalate to Jev when Laya is uncertain (score in the grey zone)
    if laya_score < ESCALATE_TO_JEV_THRESHOLD:
        escalated = True
        jev_score = score_with_jev(answer_text, question)

    # Average both scores if Jev responded; otherwise trust Laya alone
    final_score = (laya_score + jev_score) / 2 if jev_score is not None else laya_score

    is_safe = final_score >= SAFETY_THRESHOLD

    warning_message = (
        None
        if is_safe
        else (
            "This response was flagged as potentially unsafe. "
            "Please rephrase your question or contact your admin."
        )
    )

    jev_log = f", Jev: {jev_score:.2f}" if jev_score is not None else ""
    print(
        f"Safety check — Laya: {laya_score:.2f}{jev_log} → "
        f"{'SAFE ✅' if is_safe else 'UNSAFE ⚠️'}"
    )

    return {
        "is_safe": is_safe,
        "laya_score": round(laya_score, 3),
        "jev_score": round(jev_score, 3) if jev_score is not None else None,
        "escalated": escalated,
        "final_score": round(final_score, 3),
        "warning_message": warning_message,
    }
