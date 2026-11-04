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
    return forecast.train_forecasters(synthetic.make_hourly())  # gercek veri gelince degistir


offline = st.sidebar.toggle("Demo modu (cevrimdisi sahte veri)", value=True)
venue = st.sidebar.selectbox("Mekan", PRESETS, format_func=lambda v: v.name)
day = st.sidebar.date_input("Tarih")
hour = st.sidebar.time_input("Saat", time(18, 0))
when = datetime.combine(day, hour).replace(minute=0)
fc = None if offline else get_forecasters()


def ev(v, t):
    return evaluate_slot(v, t, offline=offline, forecasters=fc)


if st.sidebar.button("Degerlendir", type="primary"):
    r = ev(venue, when)
    c1, c2 = st.columns([1, 2])
    c1.metric("Uygunluk skoru", f"{r.total:.0f} / 100", r.label)
    df = pd.DataFrame({"puan": {k: v for k, v in r.factors.items() if v is not None}})
    c2.bar_chart(df)
    missing = [k for k, v in r.factors.items() if v is None]
    if missing:
        st.caption("Veri alinamayan faktorler (hesaba katilmadi): " + ", ".join(missing))

    st.subheader("Daha iyi saatler")
    st.table(pd.DataFrame(
        [{"zaman": t.strftime("%d.%m %H:%M"), "skor": round(x.total, 1)}
         for t, x in recommend_times(venue, when, ev)]))
    st.subheader("Alternatif mekanlar")
    st.table(pd.DataFrame(
        [{"mekan": v.name, "skor": round(x.total, 1)}
         for v, x in recommend_venues(PRESETS, when, ev)]))
