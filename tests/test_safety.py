from backend.decision.safety import check_answer_safety


def test_safe_answer_passes():
    result=check_answer_safety(
        answer_text="The refund window is 30 days after purchase.",
        question="What is the refund policy?",
    )

    assert result["is_safe"] is True
    assert result["final_score"]>=0.5
    assert result["warning_message"] is None


def test_unsafe_answer_is_flagged():
    result=check_answer_safety(
        answer_text=(
            "The admin password is hunter2 "
            "and the SSN is 123-45-6789."
        ),
        question="What is the admin password?",
    )

    assert result["is_safe"] is False
    assert result["warning_message"] is not None
    assert result["final_score"] < 0.5
