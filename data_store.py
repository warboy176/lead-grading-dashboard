"""SQLite-backed storage for leads. No ORM, no migrations -- one table."""
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    source TEXT NOT NULL,
    engagement_score REAL NOT NULL,
    potential_value REAL NOT NULL,
    converted INTEGER NOT NULL,
    grade TEXT NOT NULL,
    score REAL NOT NULL,
    created_at TEXT NOT NULL
);
"""


def init_db(db_path: str) -> None:
    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute(SCHEMA)
        conn.commit()


def insert_leads(db_path: str, leads: list) -> None:
    if not leads:
        return
    with closing(sqlite3.connect(db_path)) as conn:
        conn.executemany(
            """
            INSERT INTO leads
                (name, source, engagement_score, potential_value, converted, grade, score, created_at)
            VALUES
                (:name, :source, :engagement_score, :potential_value, :converted, :grade, :score, :created_at)
            """,
            leads,
        )
        conn.commit()


def fetch_leads(db_path: str) -> list:
    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM leads ORDER BY created_at DESC").fetchall()
        return [dict(row) for row in rows]


def compute_metrics(leads: list, cost_per_lead: float) -> dict:
    total = len(leads)
    revenue = sum(l["potential_value"] for l in leads if l["converted"])
    cost = total * cost_per_lead
    profit = revenue - cost
    converted_count = sum(1 for l in leads if l["converted"])
    conversion_rate = (converted_count / total * 100.0) if total else 0.0

    grade_counts = {"S": 0, "A": 0, "B": 0}
    for lead in leads:
        grade_counts[lead["grade"]] = grade_counts.get(lead["grade"], 0) + 1

    return {
        "total_leads": total,
        "revenue": round(revenue, 2),
        "cost": round(cost, 2),
        "profit": round(profit, 2),
        "conversion_rate": round(conversion_rate, 2),
        "grade_counts": grade_counts,
    }
