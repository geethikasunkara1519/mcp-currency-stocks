import os
import re
import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from tools import (
    normalize_country,
    get_currency,
    get_exchange_rates,
    get_stock_exchange_info,
    get_index_values,
    get_maps_link,
)

load_dotenv()

st.set_page_config(page_title="Currency & Stock Market Agent", page_icon="💱", layout="wide")
st.title("💱 Currency & Stock Market Agent")
st.write("Sample: **Give me currency and stock market details for Japan**")

user_prompt = st.text_input(
    "Prompt",
    value="Give me currency and stock market details for Japan"
)

def extract_country(prompt: str) -> str:
    # Extract last word after "for", else try common country names
    m = re.search(r"\bfor\s+(.+)$", prompt.strip(), re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # fallback: if user just typed country name
    return prompt.strip()

def build_answer(country: str) -> dict:
    country_norm = normalize_country(country)

    currency = get_currency(country_norm)
    if not currency:
        return {"error": f"Country not supported yet: {country_norm}"}

    currency_name, currency_code = currency
    fx = get_exchange_rates(currency_code)

    stock_info = get_stock_exchange_info(country_norm)
    if not stock_info:
        return {"error": f"Stock exchange data not configured for: {country_norm}"}

    index_values = get_index_values(country_norm)
    maps_link = get_maps_link(stock_info["hq"])

    return {
        "country": country_norm,
        "currency_name": currency_name,
        "currency_code": currency_code,
        "fx_rates": fx,
        "exchange_name": stock_info["exchange"],
        "indices": stock_info["indices"],
        "index_values": index_values,
        "hq_location": stock_info["hq"],
        "maps_link": maps_link
    }

def render_output(data: dict):
    st.subheader(f"✅ Results for {data['country']}")

    st.markdown("### 1️⃣ Official Currency")
    st.write(f"**{data['currency_name']} ({data['currency_code']})**")

    st.markdown("### 2️⃣ Exchange Rate (1 unit → USD, INR, GBP, EUR)")
    st.write(data["fx_rates"])

    st.markdown("### 3️⃣ Major Stock Exchange + Indices")
    st.write(f"**Exchange:** {data['exchange_name']}")
    st.write("**Indices:**")
    st.write(data["indices"])

    st.markdown("### 4️⃣ Current Index Values (Yahoo Finance)")
    st.write(data["index_values"])

    st.markdown("### 5️⃣ Google Maps Pin (Stock Exchange HQ)")
    st.markdown(f"[📍 Open Maps Pin]({data['maps_link']})")
    st.write(f"HQ: {data['hq_location']}")

if st.button("Get Details"):
    country = extract_country(user_prompt)
    data = build_answer(country)

    if "error" in data:
        st.error(data["error"])
    else:
        render_output(data)

        with st.expander("🔎 Debug (raw output)"):
            st.write(data)

