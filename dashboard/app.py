"""Streamlit dashboard over the synthetic game.db.

Run: streamlit run dashboard/app.py   (after `make data`)
"""
import os
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st

BASE = os.path.dirname(__file__)
DB = os.path.join(BASE, "..", "data", "game.db")
SQL_DIR = os.path.join(BASE, "..", "sql")


@st.cache_data(ttl=60)
def q(sql: str) -> pd.DataFrame:
    con = sqlite3.connect(DB)
    try:
        return pd.read_sql(sql, con)
    finally:
        con.close()


def sql_file(name: str) -> str:
    with open(os.path.join(SQL_DIR, name), encoding="utf-8") as f:
        return f.read()


st.set_page_config(page_title="Game Analytics — demo", layout="wide")
st.title("🎮 Game Analytics — demo dashboard")
st.caption("Синтетические данные. Демонстрация: ключевые метрики, ARPU по сегментам, воронка.")

players = int(q("SELECT COUNT(*) n FROM players").n[0])
rev = float(q("SELECT COALESCE(SUM(ad_revenue + iap_revenue), 0) r FROM revenue").r[0])
c1, c2, c3 = st.columns(3)
c1.metric("Players", f"{players:,}")
c2.metric("Revenue", f"${rev:,.0f}")
c3.metric("ARPU", f"${rev / players:.3f}" if players else "—")

st.subheader("ARPU по сегментам RAM устройства")
seg = q(sql_file("03_unit_economics.sql"))
st.dataframe(seg, use_container_width=True)
st.plotly_chart(px.bar(seg, x="ram_group", y="arpu", title="ARPU by RAM segment"),
                use_container_width=True)

st.subheader("Воронка")
st.dataframe(q(sql_file("02_funnel_conversion.sql")), use_container_width=True)
