"""Deterministic lead scoring. No model, no API call -- just arithmetic you can audit."""

S_THRESHOLD = 80.0
A_THRESHOLD = 55.0

# A lead whose deal size reaches this many dollars maxes out the value half
# of the score. Tune for your own average deal size.
VALUE_CAP_USD = 5000.0


def lead_score(engagement_score: float, potential_value: float) -> float:
    """Blend how engaged a lead is with how much the deal could be worth.

    Both inputs are scaled to 0-100 and combined 60/40 in favor of
    engagement, since an eager cheap lead tends to close faster than a
    disengaged expensive one.
    """
    engagement = max(0.0, min(100.0, engagement_score))
    value_score = max(0.0, min(100.0, (potential_value / VALUE_CAP_USD) * 100.0))
    score = 0.6 * engagement + 0.4 * value_score
    return round(score, 1)


def grade_from_score(score: float) -> str:
    if score >= S_THRESHOLD:
        return "S"
    if score >= A_THRESHOLD:
        return "A"
    return "B"


def grade_lead(engagement_score: float, potential_value: float) -> dict:
    score = lead_score(engagement_score, potential_value)
    return {"score": score, "grade": grade_from_score(score)}
