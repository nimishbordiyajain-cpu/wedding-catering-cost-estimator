import streamlit as st
import pandas as pd
import joblib
import json
from pathlib import Path
import calendar

st.set_page_config(page_title="Wedding Catering Cost Estimator", page_icon="🍽️", layout="centered")

BASE_DIR = Path(__file__).resolve().parent

@st.cache_resource
def load_artifacts():
    pipeline = joblib.load(BASE_DIR / "catering_cost_model.joblib")
    metadata = json.loads((BASE_DIR / "model_metadata.json").read_text(encoding="utf-8"))
    return pipeline, metadata

model, metadata = load_artifacts()
tier_mapping = metadata["tier_mapping"]
feature_names = metadata["feature_names"]
guest_min = metadata["guest_count_min"]
guest_max = metadata["guest_count_max"]

st.title("Wedding Catering Cost Estimator")
st.write("Get an instant indicative catering quote for your banquet event.")

with st.sidebar:
    st.header("Booking details")
    menu_tier = st.selectbox("Menu tier", ["Basic", "Standard", "Premium"])
    guest_count = st.slider("Guest count", min_value=50, max_value=1500, value=300, step=10)
    live_counters = st.slider("Number of live counters", min_value=0, max_value=10, value=3, step=1)
    event_month = st.selectbox(
        "Event month", list(range(1, 13)),
        format_func=lambda month: calendar.month_name[month]
    )

input_data = pd.DataFrame([{
    "guest_count": guest_count,
    "menu_tier_level": tier_mapping[menu_tier],
    "live_counters": live_counters,
    "event_month": event_month
}], columns=feature_names)

per_plate = max(0.0, float(model.predict(input_data)[0]))
total_quote = per_plate * guest_count

st.subheader("Estimated quote")
col1, col2 = st.columns(2)
col1.metric("Per-plate cost", f"₹{per_plate:,.2f}")
col2.metric("Total catering quote", f"₹{total_quote:,.2f}")

if guest_count < guest_min or guest_count > guest_max:
    st.warning(
        f"Guest count is outside the historical booking range "
        f"({guest_min}–{guest_max}). This estimate may be less reliable."
    )
else:
    st.success(f"Guest count is within the historical booking range ({guest_min}–{guest_max}).")

st.caption(f"Model test MAE: ₹{metadata['mae_inr']:,.2f} per plate.")
st.info("This estimate is generated from synthetic academic data; actual catering prices may differ.")
