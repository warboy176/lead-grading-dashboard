# The "AI dashboard that grades your leads" post, rebuilt for free

An account called li.workflow posted a clip of a live dashboard: revenue, profit, and cost in one view, with "AI" grading leads as B, A, or S. No price was stated on the post, just a prompt to DM "PLAYBOOK" for the next steps. That's the pattern worth naming — the dashboard itself is a normal weekend build, the DM is the actual funnel.

So here's the dashboard, with the funnel removed: github.com/warboy176/lead-grading-dashboard

It's a Streamlit app backed by SQLite. It computes revenue, cost, and profit from a table of leads, and grades each one B, A, or S using a transparent rule: 60% engagement score, 40% deal size, both scaled 0-100. You can read the whole scoring function in about ten seconds. It ships with a synthetic lead generator so the dashboard isn't empty on first run, a button to simulate new leads arriving, and a form to grade a lead you type in yourself. If you want a sentence of AI commentary bolted on top of a grade, point it at a local Ollama server or any OpenAI-compatible endpoint — but the grade itself never depends on that being up.

What it is not: it isn't wired to your actual CRM or payment processor, the "AI" grading is arithmetic you can audit rather than a trained model, and "live" means it recomputes on interaction, not a push feed off your real sales pipeline. The honest-limits section in the README spells out exactly which numbers are assumptions (the cost-per-lead figure, the grade thresholds) so you can swap them for your own before trusting anything it shows you.

A paid V2 only happens if something here turns out to be worth building properly — a real CRM integration, a trained classifier, whatever earns it. Until then this stays free, because a dashboard that reads a SQLite table doesn't need a paywall.

Witness me.
