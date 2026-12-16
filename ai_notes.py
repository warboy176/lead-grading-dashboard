"""Optional AI commentary on a lead. Grading never needs this -- it only adds
a sentence of narrative on top of the rule-based grade from grader.py.

Calls any OpenAI-compatible chat completions endpoint (Ollama by default).
If the endpoint isn't reachable, it fails soft with a labelled message
instead of crashing the dashboard.
"""
import requests

from config import FORGE_ENDPOINT, FORGE_MODEL, FORGE_API_KEY

MAX_NOTE_CHARS = 300


def build_messages(lead_summary: str, grade: str) -> list:
    return [
        {
            "role": "system",
            "content": "You are a terse sales assistant. In one short sentence, "
            "explain why a lead might deserve its grade. No hype, no emojis.",
        },
        {
            "role": "user",
            "content": f"Lead: {lead_summary}\nAssigned grade: {grade}\n"
            "Give one short sentence of commentary.",
        },
    ]


def parse_ai_response(raw_text: str) -> str:
    """Clean up a model's raw text reply into a short, displayable note."""
    text = (raw_text or "").strip().strip('"').strip()
    if not text:
        return "(model returned an empty reply)"
    if len(text) > MAX_NOTE_CHARS:
        text = text[: MAX_NOTE_CHARS - 3] + "..."
    return text


def get_ai_note(lead_summary: str, grade: str, timeout: float = 8.0) -> str:
    try:
        resp = requests.post(
            f"{FORGE_ENDPOINT.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {FORGE_API_KEY}"},
            json={
                "model": FORGE_MODEL,
                "messages": build_messages(lead_summary, grade),
                "temperature": 0.4,
            },
            timeout=timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        raw = data["choices"][0]["message"]["content"]
        return parse_ai_response(raw)
    except Exception as exc:
        return (
            "(no AI endpoint reachable -- set FORGE_ENDPOINT/FORGE_MODEL to an "
            f"OpenAI-compatible server such as Ollama. The rule-based grade above "
            f"doesn't need this. [{type(exc).__name__}])"
        )
