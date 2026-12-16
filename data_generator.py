"""Synthetic lead feed for demo purposes. Not real business data -- see README."""
import random
from datetime import datetime, timedelta

from grader import grade_lead

SOURCES = ["Website", "Social Media", "Email Campaign", "Referral", "Paid Ad", "Conference"]


def generate_leads(n: int, start_id: int = 0, seed: int = None) -> list:
    rng = random.Random(seed)
    now = datetime.now()
    leads = []
    for i in range(n):
        engagement = round(max(0.0, min(100.0, rng.gauss(50, 20))), 1)
        potential_value = round(max(50.0, rng.lognormvariate(8.5, 0.6)), 2)
        source = rng.choice(SOURCES)
        converted = rng.random() < 0.15
        graded = grade_lead(engagement, potential_value)
        created_at = now - timedelta(minutes=rng.randint(0, 60 * 24 * 30))
        leads.append(
            {
                "name": f"Lead-{start_id + i + 1}",
                "source": source,
                "engagement_score": engagement,
                "potential_value": potential_value,
                "converted": int(converted),
                "grade": graded["grade"],
                "score": graded["score"],
                "created_at": created_at.isoformat(),
            }
        )
    return leads
