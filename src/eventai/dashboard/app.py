"""Web dashboard: streamlit run src/eventai/dashboard/app.py"""
from datetime import datetime, time

import pandas as pd
import streamlit as st

from eventai import forecast, synthetic
from eventai.pipeline import evaluate_slot
from eventai.recommend import recommend_times, recommend_venues
from eventai.venues import PRESETS

st.set_page_config(page_title="AI Event Management", layout="wide")
st.title("AI-Based Event Management System")


@st.cache_resource
def get_forecasters():
    return forecast.train_forecasters(synthetic.make_hourly())  # replace once real data is available


offline = st.sidebar.toggle("Demo mode (offline fake data)", value=True)
venue = st.sidebar.selectbox("Venue", PRESETS, format_func=lambda v: v.name)
day = st.sidebar.date_input("Date")
hour = st.sidebar.time_input("Time", time(18, 0))
when = datetime.combine(day, hour).replace(minute=0)
fc = None if offline else get_forecasters()


def ev(v, t):
    return evaluate_slot(v, t, offline=offline, forecasters=fc)


if st.sidebar.button("Evaluate", type="primary"):
    r = ev(venue, when)
    c1, c2 = st.columns([1, 2])
    c1.metric("Suitability score", f"{r.total:.0f} / 100", r.label)
    df = pd.DataFrame({"score": {k: v for k, v in r.factors.items() if v is not None}})
    c2.bar_chart(df)
    missing = [k for k, v in r.factors.items() if v is None]
    if missing:
        st.caption("Factors with no data (not included in the score): " + ", ".join(missing))

    st.subheader("Better times")
    st.table(pd.DataFrame(
        [{"time": t.strftime("%d.%m %H:%M"), "score": round(x.total, 1)}
         for t, x in recommend_times(venue, when, ev)]))
    st.subheader("Alternative venues")
    st.table(pd.DataFrame(
        [{"venue": v.name, "score": round(x.total, 1)}
         for v, x in recommend_venues(PRESETS, when, ev)]))
