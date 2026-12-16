import os

# Optional AI commentary endpoint. Defaults to a local Ollama server speaking
# the OpenAI-compatible API. Grading itself never depends on this being up.
FORGE_ENDPOINT = os.environ.get("FORGE_ENDPOINT", "http://localhost:11434/v1")
FORGE_MODEL = os.environ.get("FORGE_MODEL", "llama3.2")
FORGE_API_KEY = os.environ.get("FORGE_API_KEY", "ollama")

DB_PATH = os.environ.get("LEADS_DB_PATH", "leads.db")

# Assumed cost to acquire one lead (ads, tools, time). Not derived from any
# real accounting system -- tune it with the LEAD_COST_USD env var.
LEAD_COST_USD = float(os.environ.get("LEAD_COST_USD", "18"))
