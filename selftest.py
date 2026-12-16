"""End-to-end check of the grading logic, the data store, and AI-note parsing.

No network calls: the "model reply" used below is a hardcoded CANNED_MODEL_REPLY
string standing in for whatever an LLM would say, fed straight into the parsing
function.
"""
import os
import sys
import tempfile
from unittest.mock import patch

import ai_notes
import data_generator
import data_store
import grader

CANNED_MODEL_REPLY = (
    '  "This lead has strong engagement and a sizeable deal, worth a fast follow-up."  '
)


def check(label, condition):
    status = "ok" if condition else "FAIL"
    print(f"[{status}] {label}")
    if not condition:
        raise AssertionError(label)


def test_grader():
    low = grader.grade_lead(engagement_score=10, potential_value=100)
    mid = grader.grade_lead(engagement_score=70, potential_value=3000)
    high = grader.grade_lead(engagement_score=95, potential_value=5000)

    check("low-engagement/low-value lead grades B", low["grade"] == "B")
    check("mid lead grades A", mid["grade"] == "A")
    check("high-engagement/high-value lead grades S", high["grade"] == "S")
    check("score is monotonic with engagement", low["score"] < mid["score"] < high["score"])

    check("score caps at 100 for huge potential_value", grader.lead_score(100, 1_000_000) == 100.0)
    check("score floors at 60*0 for zero engagement/value", grader.lead_score(0, 0) == 0.0)


def test_data_generator():
    leads = data_generator.generate_leads(25, seed=7)
    check("generator returns requested count", len(leads) == 25)
    check(
        "every generated lead has a valid grade consistent with grader.py",
        all(
            lead["grade"] == grader.grade_from_score(lead["score"])
            and lead["score"] == grader.lead_score(lead["engagement_score"], lead["potential_value"])
            for lead in leads
        ),
    )
    check(
        "engagement scores stay within 0-100",
        all(0.0 <= lead["engagement_score"] <= 100.0 for lead in leads),
    )
    # Deterministic seed should reproduce the same first lead every run
    # (created_at is clock-dependent, so compare everything else).
    leads_again = data_generator.generate_leads(25, seed=7)
    first, first_again = dict(leads[0]), dict(leads_again[0])
    first.pop("created_at")
    first_again.pop("created_at")
    check("seeded generation is reproducible", first == first_again)


def test_data_store():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.remove(path)
    try:
        data_store.init_db(path)
        crafted = [
            {"name": "A", "source": "Website", "engagement_score": 90, "potential_value": 4000,
             "converted": 1, "grade": "S", "score": 92.0, "created_at": "2026-01-01T00:00:00"},
            {"name": "B", "source": "Referral", "engagement_score": 60, "potential_value": 1500,
             "converted": 0, "grade": "A", "score": 58.0, "created_at": "2026-01-02T00:00:00"},
            {"name": "C", "source": "Paid Ad", "engagement_score": 10, "potential_value": 200,
             "converted": 1, "grade": "B", "score": 7.6, "created_at": "2026-01-03T00:00:00"},
        ]
        data_store.insert_leads(path, crafted)
        fetched = data_store.fetch_leads(path)
        check("fetch returns all inserted leads", len(fetched) == 3)

        metrics = data_store.compute_metrics(fetched, cost_per_lead=10.0)
        expected_revenue = 4000 + 200  # only converted leads count
        expected_cost = 3 * 10.0
        check("revenue sums only converted leads' potential_value", metrics["revenue"] == expected_revenue)
        check("cost is total_leads * cost_per_lead", metrics["cost"] == expected_cost)
        check("profit is revenue minus cost", metrics["profit"] == expected_revenue - expected_cost)
        check("conversion_rate reflects 2 of 3 leads converting", metrics["conversion_rate"] == round(2 / 3 * 100, 2))
        check("grade_counts tallies each grade once", metrics["grade_counts"] == {"S": 1, "A": 1, "B": 1})
    finally:
        if os.path.exists(path):
            os.remove(path)


def test_ai_notes():
    note = ai_notes.parse_ai_response(CANNED_MODEL_REPLY)
    check("parse_ai_response strips whitespace/quotes", note == CANNED_MODEL_REPLY.strip().strip('"').strip())
    check("parse_ai_response handles empty replies", ai_notes.parse_ai_response("   ") == "(model returned an empty reply)")

    long_reply = "x" * 500
    truncated = ai_notes.parse_ai_response(long_reply)
    check("parse_ai_response caps length", len(truncated) <= ai_notes.MAX_NOTE_CHARS)
    check("parse_ai_response truncation ends with ellipsis", truncated.endswith("..."))

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": CANNED_MODEL_REPLY}}]}

    with patch("ai_notes.requests.post", return_value=FakeResponse()):
        note = ai_notes.get_ai_note("Lead-1 from Website, engagement 80, potential value $3000", "A")
        check("get_ai_note returns the parsed canned reply when the endpoint succeeds",
              note == CANNED_MODEL_REPLY.strip().strip('"').strip())

    with patch("ai_notes.requests.post", side_effect=ConnectionError("no server")):
        note = ai_notes.get_ai_note("Lead-2 from Referral, engagement 40, potential value $500", "B")
        check("get_ai_note fails soft with a labelled fallback when no endpoint is reachable",
              "no AI endpoint reachable" in note)


def main():
    test_grader()
    test_data_generator()
    test_data_store()
    test_ai_notes()
    print("SELFTEST PASS")


if __name__ == "__main__":
    try:
        main()
    except AssertionError:
        sys.exit(1)
