<img src="cover.png" alt="lead-grading-dashboard" width="100%">

# lead-grading-dashboard

**A free, open-source rebuild of the "live AI dashboard that grades your leads" post doing the rounds on Instagram.**

An account called li.workflow posted that a single live dashboard can show revenue, profit, and cost while "AI" grades leads as B, A, or S, and to DM "PLAYBOOK" for the next steps. This is that dashboard, minus the DM funnel: a Streamlit app, a SQLite table, and a scoring rule you can read top to bottom in two minutes. No account required, no paid API required.

## What it does

- Runs a Streamlit dashboard showing revenue, cost, and profit computed from a table of leads.
- Grades every lead B, A, or S with a deterministic rule in `grader.py`: 60% engagement score, 40% deal size, both scaled 0-100.
- Ships with a synthetic lead generator (`data_generator.py`) so the dashboard has data to show on first run, plus a button to simulate a new batch of leads arriving.
- Lets you type in a lead by hand and get an instant grade.
- Can optionally call an OpenAI-compatible chat endpoint (Ollama by default) for one sentence of AI commentary on a graded lead. This is additive flavor text, not the grade itself.

## Run it

```
pip install -r requirements.txt
streamlit run main.py
```

Optional, for the AI commentary button (needs a local [Ollama](https://ollama.com) server or any OpenAI-compatible endpoint):

```
export FORGE_ENDPOINT=http://localhost:11434/v1
export FORGE_MODEL=llama3.2
streamlit run main.py
```

Run the test suite:

```
python3 selftest.py
```

## What it is not

- Not connected to your CRM, payment processor, or ad accounts. The leads it shows on first launch are synthetic, generated locally, clearly labelled as such in the app.
- Not a trained machine-learning model. The "AI" in the grading is a transparent arithmetic rule you can read in `grader.py`. The optional LLM call only adds a sentence of commentary; it never decides the grade.
- Not a real-time data feed. "Live" means the page recomputes from the database on every interaction and has a button to simulate new leads landing, not a push subscription to your actual sales pipeline.
- Not the PLAYBOOK from the original post. There is no DM funnel, no upsell, no "next steps" beyond this repository.

## The honest limits

- Cost per lead is a flat, configurable assumption (`LEAD_COST_USD`, default $18), not pulled from any accounting system. Change it or wire in real spend data yourself.
- The B/A/S thresholds (55 and 80 out of 100) and the 60/40 engagement/value weighting are reasonable defaults, not something fit to your business. Edit `grader.py` if your funnel looks different.
- The AI commentary fails soft: if no OpenAI-compatible endpoint is reachable, you get a clearly labelled fallback message instead of a crash, and the grade above it stands regardless.
- SQLite is a single file with no concurrent-writer story. Fine for one person watching their own dashboard, not for a team hammering it at once.

## How it fits together

| File | Role |
|---|---|
| `main.py` | The Streamlit dashboard: metrics, grade chart, lead table, manual grading form. |
| `grader.py` | The deterministic B/A/S scoring rule. No dependencies, no network. |
| `ai_notes.py` | Optional one-sentence AI commentary via any OpenAI-compatible endpoint (Ollama by default). Fails soft without one. |
| `data_store.py` | SQLite schema, inserts, fetches, and the revenue/cost/profit math. |
| `data_generator.py` | Synthetic lead generator used to seed the demo and simulate new arrivals. |
| `config.py` | All environment-variable knobs: DB path, lead cost assumption, AI endpoint settings. |
| `selftest.py` | End-to-end checks of grading, storage math, and AI-note parsing with no network calls. |

Built by Warboy. Free, and it stays free.
