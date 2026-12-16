from datetime import datetime

import pandas as pd
import streamlit as st

from ai_notes import get_ai_note
from config import DB_PATH, LEAD_COST_USD
from data_generator import SOURCES, generate_leads
from data_store import compute_metrics, fetch_leads, init_db, insert_leads
from grader import grade_lead

st.set_page_config(page_title="Lead Grading Dashboard", layout="wide")

init_db(DB_PATH)
leads = fetch_leads(DB_PATH)
if not leads:
    insert_leads(DB_PATH, generate_leads(150, seed=42))
    leads = fetch_leads(DB_PATH)

st.title("Lead Grading Dashboard")
st.caption(
    "Demo feed of synthetic leads. Point data_store.py at your real CRM/orders "
    "table to make the numbers real -- see README for what this is not."
)

col_a, col_b = st.columns([1, 3])
with col_a:
    if st.button("Simulate new leads (+5)"):
        insert_leads(DB_PATH, generate_leads(5, start_id=len(leads)))
        st.rerun()
with col_b:
    st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

leads = fetch_leads(DB_PATH)
metrics = compute_metrics(leads, LEAD_COST_USD)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Revenue", f"${metrics['revenue']:,.2f}")
m2.metric("Cost", f"${metrics['cost']:,.2f}")
m3.metric("Profit", f"${metrics['profit']:,.2f}")
m4.metric("Conversion rate", f"{metrics['conversion_rate']}%")

st.subheader("Lead grades")
st.bar_chart(pd.DataFrame({"count": metrics["grade_counts"]}))

st.subheader("Recent leads")
df = pd.DataFrame(leads)
st.dataframe(
    df[["id", "name", "source", "engagement_score", "potential_value", "converted", "score", "grade", "created_at"]].head(50),
    use_container_width=True,
)

st.subheader("Grade a new lead")
with st.form("grade_form"):
    name = st.text_input("Lead name", "New Lead")
    source = st.selectbox("Source", SOURCES)
    engagement = st.slider("Engagement score", 0, 100, 50)
    potential_value = st.number_input("Potential value ($)", min_value=0.0, value=1000.0, step=50.0)
    submitted = st.form_submit_button("Grade lead")

if submitted:
    result = grade_lead(engagement, potential_value)
    st.session_state["last_grade"] = {
        "name": name,
        "source": source,
        "engagement_score": engagement,
        "potential_value": potential_value,
        **result,
    }
    insert_leads(
        DB_PATH,
        [
            {
                "name": name,
                "source": source,
                "engagement_score": engagement,
                "potential_value": potential_value,
                "converted": 0,
                "grade": result["grade"],
                "score": result["score"],
                "created_at": datetime.now().isoformat(),
            }
        ],
    )

if "last_grade" in st.session_state:
    lg = st.session_state["last_grade"]
    st.success(f"Grade: {lg['grade']}  (score {lg['score']}/100)")
    if st.button("Get AI commentary (needs an OpenAI-compatible endpoint, default Ollama)"):
        summary = f"{lg['name']} from {lg['source']}, engagement {lg['engagement_score']}, potential value ${lg['potential_value']}"
        st.info(get_ai_note(summary, lg["grade"]))
