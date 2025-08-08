import os
import requests
import pandas as pd
import streamlit as st
from datetime import datetime
from urllib.parse import urljoin, urlparse
import time

BASE = os.environ.get("VALGRESULTAT_BASE", "https://valgresultat.no/api/")
HEADERS = {"User-Agent": "valgresultat-streamlit/1.1"}
MIN_INTERVAL_SECONDS = 30

st.set_page_config(page_title="Valgresultat — kommuner", layout="wide")
st.title("📊 Valgresultat — kommuneresultater (alltid på polling)")

# Les polling-interval fra URL
params = st.experimental_get_query_params()
interval_seconds = 60
if "interval" in params:
    try:
        interval_seconds = max(int(params["interval"][0]), MIN_INTERVAL_SECONDS)
    except:
        pass

year = st.selectbox("År", ["2021", "2025"], index=0)
st.caption("Valgtype er fastsatt til stortingsvalg (st)")

def get_json(path: str):
    url = urljoin(BASE, path.lstrip("/"))
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.json()

def list_children(path: str):
    data = get_json(path)
    children = []
    if isinstance(data, dict) and "underliggende" in data:
        for c in data["underliggende"]:
            if c.get("href"):
                children.append(c["href"])
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict) and item.get("href"):
                children.append(item["href"])
    return children

def fetch_kommune_results(year: str):
    rows = []
    root_path = f"{year}/st"
    fylker = list_children(root_path)
    for fylke_path in fylker:
        fylke_id = fylke_path.strip("/").split("/")[-1]
        kommuner = list_children(fylke_path)
        for kommune_path in kommuner:
            kommune_id = kommune_path.strip("/").split("/")[-1]
            data = get_json(kommune_path)
            partis = data.get("partier") or []
            if not partis:
                continue
            for parti in partis:
                rows.append({
                    "timestamp_utc": datetime.utcnow().isoformat(),
                    "aar": year,
                    "valtype": "st",
                    "fylke_id": fylke_id,
                    "kommune_id": kommune_id,
                    "kommune_navn": data.get("navn"),
                    "partikode": parti.get("partikode") or parti.get("kode"),
                    "partinavn": parti.get("partinavn") or parti.get("navn"),
                    "stemmer": (parti.get("stemmer") or {}).get("totalt"),
                    "prosent": (parti.get("prosent") or {}).get("totalt"),
                })
    df = pd.DataFrame(rows)
    return df

placeholder = st.empty()

while True:
    try:
        with placeholder.container():
            with st.spinner(f"Henter kommuneresultater for {year}/st ..."):
                df = fetch_kommune_results(year)
                if df.empty:
                    st.warning("Ingen resultater funnet — API-et har kanskje ikke data for valgt år ennå.")
                else:
                    st.success(f"Hentet {len(df)} rader ({df['kommune_id'].nunique()} kommuner)")
                    st.dataframe(df)
                    csv = df.to_csv(index=False).encode("utf-8")
                    st.download_button("⬇️ Last ned CSV", csv, file_name=f"valg_{year}_st.csv", mime="text/csv")
        time.sleep(interval_seconds)
    except Exception as e:
        st.error(f"Feil under henting: {e}")
        time.sleep(interval_seconds)
