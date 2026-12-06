import calendar
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="WedWise | Catering Cost Estimator", page_icon="💍", layout="wide", initial_sidebar_state="collapsed")
BASE_DIR = Path(__file__).resolve().parent

@st.cache_resource
def load_artifacts():
    pipeline = joblib.load(BASE_DIR / "catering_cost_model.joblib")
    metadata = json.loads((BASE_DIR / "model_metadata.json").read_text(encoding="utf-8"))
    return pipeline, metadata

model, metadata = load_artifacts()
tier_mapping = metadata["tier_mapping"]
feature_names = metadata["feature_names"]
guest_min = int(metadata["guest_count_min"])
guest_max = int(metadata["guest_count_max"])

st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
:root{--ink:#202A35;--muted:#687582;--gold:#B88A45;--gold-soft:#F5EBDD;--paper:#FBF9F5;--line:#EAE4DA}
.stApp{background:var(--paper);color:var(--ink)}
[data-testid="stHeader"]{background:rgba(251,249,245,.92)}
.block-container{max-width:1240px;padding-top:2rem;padding-bottom:3rem}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
h1,h2,h3{color:var(--ink)}
.hero{background:linear-gradient(115deg,#202A35 0%,#344353 65%,#58616A 100%);border-radius:24px;padding:34px 38px;color:#fff;position:relative;overflow:hidden;margin-bottom:24px;box-shadow:0 14px 34px rgba(32,42,53,.13)}
.hero:after{content:"✦";position:absolute;right:48px;top:5px;font-size:150px;line-height:1;color:rgba(255,255,255,.07)}
.eyebrow{color:#E8C995;text-transform:uppercase;letter-spacing:2px;font-size:11px;font-weight:700;margin-bottom:10px}
.hero h1{color:white;font-family:'Playfair Display',serif;font-size:clamp(30px,4vw,43px);line-height:1.15;margin:0 0 10px}
.hero p{color:#E2E7EA;font-size:15px;margin:0;max-width:650px}
.hero-tag{display:inline-block;margin-top:20px;padding:7px 12px;border:1px solid rgba(255,255,255,.24);border-radius:99px;color:#F2DDBB;font-size:11px;letter-spacing:.4px}
.section-kicker{color:var(--gold);font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1.6px;margin:2px 0 5px}
.section-title{font-family:'Playfair Display',serif;font-size:25px;font-weight:700;color:var(--ink);margin:0 0 5px}
.section-sub{color:var(--muted);font-size:13px;margin-bottom:18px}
.quote-panel{background:linear-gradient(145deg,#fff 0%,#FCF8F0 100%);border:1px solid #E8DCC9;border-radius:20px;padding:25px;box-shadow:0 10px 26px rgba(120,91,48,.08)}
.quote-label{color:var(--muted);font-size:12px;font-weight:600}
.quote-price{color:var(--ink);font-family:'Playfair Display',serif;font-size:clamp(31px,4vw,42px);font-weight:700;line-height:1.2;margin:7px 0 2px}
.quote-total{color:#9A7138;font-size:24px;font-weight:700;margin-top:4px}
.mini-note{color:var(--muted);font-size:12px}
.stat-card{background:#fff;border:1px solid var(--line);border-radius:15px;padding:15px 17px;min-height:86px}
.stat-label{color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.8px;font-weight:700}
.stat-value{color:var(--ink);font-size:19px;font-weight:700;margin-top:7px}
.tier-chip{display:inline-block;background:var(--gold-soft);color:#8A642F;padding:5px 10px;border-radius:99px;font-size:11px;font-weight:700}
.footer{border-top:1px solid var(--line);margin-top:35px;padding-top:17px;color:#87919A;font-size:11px}
div[data-testid="stMetric"]{background:white;border:1px solid var(--line);padding:14px 16px;border-radius:14px}
div[data-testid="stMetricLabel"] p{color:var(--muted);font-size:12px} div[data-testid="stMetricValue"]{color:var(--ink)}
.stButton button,.stDownloadButton button{border-radius:10px;border:1px solid #B88A45;background:#B88A45;color:white;font-weight:700;min-height:42px}
.stButton button:hover,.stDownloadButton button:hover{background:#9D7339;border-color:#9D7339;color:white}
[data-testid="stSelectbox"] label,[data-testid="stSlider"] label{color:#344353;font-weight:600}
@media(max-width:700px){.block-container{padding-left:1rem;padding-right:1rem}.hero{padding:25px 22px;border-radius:18px}}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="eyebrow">A smarter way to plan your celebration</div>
  <h1>Your wedding menu.<br>One clear estimate.</h1>
  <p>Build an indicative catering quote in seconds. Adjust your guest list, menu experience and live counters to explore the cost.</p>
  <span class="hero-tag">✦ &nbsp; WEDWISE · CATERING ESTIMATOR</span>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.08, .92], gap="large")
with left:
    st.markdown('<div class="section-kicker">01 / Event details</div><div class="section-title">Shape your celebration</div><div class="section-sub">Choose the details below to calculate your estimated catering budget.</div>', unsafe_allow_html=True)
    with st.container(border=True):
        menu_tier = st.selectbox("Choose your menu experience", ["Basic", "Standard", "Premium"], index=1, help="Premium menus represent the highest menu tier in the training data.")
        descriptions = {"Basic":"Essential favourites for a simple, welcoming celebration.","Standard":"A balanced spread with more variety for your guests.","Premium":"An elevated menu experience with the widest variety."}
        st.markdown(f'<span class="tier-chip">{menu_tier.upper()} MENU</span> <span class="mini-note">{descriptions[menu_tier]}</span>', unsafe_allow_html=True)
        st.divider()
        guest_count = st.slider("Expected number of guests", 50, 1500, 300, 10, help="The model was trained on bookings with 55 to 999 guests.")
        c1,c2 = st.columns(2)
        with c1:
            live_counters = st.slider("Live food counters", 0, 10, 3, 1)
        with c2:
            event_month = st.selectbox("Event month", list(range(1,13)), index=10, format_func=lambda m: calendar.month_name[m])
    input_data = pd.DataFrame([{"guest_count":guest_count,"menu_tier_level":tier_mapping[menu_tier],"live_counters":live_counters,"event_month":event_month}], columns=feature_names)
    per_plate = max(0.0, float(model.predict(input_data)[0]))
    total_quote = per_plate * guest_count

with right:
    st.markdown('<div class="section-kicker">02 / Your estimate</div><div class="section-title">A budget to plan with</div><div class="section-sub">Your quote updates automatically as you change the event details.</div>', unsafe_allow_html=True)
    st.markdown(f'''<div class="quote-panel"><div class="quote-label">ESTIMATED PRICE PER PLATE</div><div class="quote-price">₹{per_plate:,.0f}</div><div class="mini-note">Indicative cost for the selected menu and event setup</div><div style="height:1px;background:#EAE0D2;margin:20px 0 16px"></div><div class="quote-label">ESTIMATED TOTAL CATERING BUDGET</div><div class="quote-total">₹{total_quote:,.0f}</div><div class="mini-note">Based on {guest_count:,} guests · {menu_tier} menu</div></div>''', unsafe_allow_html=True)
    st.write("")
    m1,m2 = st.columns(2)
    with m1:
        st.markdown(f'<div class="stat-card"><div class="stat-label">Guest count</div><div class="stat-value">{guest_count:,}</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="stat-card"><div class="stat-label">Live counters</div><div class="stat-value">{live_counters}</div></div>', unsafe_allow_html=True)
    st.write("")
    if guest_count < guest_min or guest_count > guest_max:
        st.warning(f"Your guest count is outside the training history ({guest_min:,}–{guest_max:,}). Treat this estimate with extra caution.")
    else:
        st.success(f"Your guest count is within the training history ({guest_min:,}–{guest_max:,}).")

st.write("")
st.divider()
st.markdown('<div class="section-kicker">03 / Compare your options</div><div class="section-title">Explore all three menu tiers</div><div class="section-sub">A like-for-like comparison using the same guest count, month and live-counter setup.</div>', unsafe_allow_html=True)
comparison_rows=[]
for tier in ["Basic","Standard","Premium"]:
    row=pd.DataFrame([{"guest_count":guest_count,"menu_tier_level":tier_mapping[tier],"live_counters":live_counters,"event_month":event_month}],columns=feature_names)
    price=max(0.0,float(model.predict(row)[0]))
    comparison_rows.append({"Menu tier":tier,"Per plate (₹)":round(price,2)})
comparison=pd.DataFrame(comparison_rows).set_index("Menu tier")
chart_col, detail_col=st.columns([1.15,.85],gap="large")
with chart_col:
    st.bar_chart(comparison,y="Per plate (₹)",use_container_width=True)
with detail_col:
    for tier in ["Basic","Standard","Premium"]:
        amount=float(comparison.loc[tier,"Per plate (₹)"])
        st.markdown(f'''<div class="stat-card" style="margin-bottom:10px"><div style="display:flex;justify-content:space-between;align-items:center"><div><div class="stat-label">{tier} menu</div><div class="stat-value">₹{amount:,.0f} <span class="mini-note">/ plate</span></div></div><div style="text-align:right"><div class="stat-label">Total</div><div style="font-weight:700;color:#9A7138">₹{amount*guest_count:,.0f}</div></div></div></div>''',unsafe_allow_html=True)

quote_export=pd.DataFrame([{"Menu tier":menu_tier,"Guest count":guest_count,"Live counters":live_counters,"Event month":calendar.month_name[event_month],"Estimated price per plate (INR)":round(per_plate,2),"Estimated total (INR)":round(total_quote,2),"Model MAE (INR per plate)":round(float(metadata["mae_inr"]),2)}])
st.write("")
download_col,note_col=st.columns([1,1],gap="large")
with download_col:
    st.download_button("↓  Download this estimate",data=quote_export.to_csv(index=False).encode("utf-8"),file_name="wedding_catering_estimate.csv",mime="text/csv",use_container_width=True)
with note_col:
    with st.expander("How reliable is this estimate?"):
        st.write(f"The model's test-set Mean Absolute Error (MAE) is **₹{metadata['mae_inr']:,.2f} per plate**. MAE represents the average absolute difference between predicted and actual values on the held-out synthetic test data.")
        st.write(f"The model's test R² score is **{metadata['r2']:.3f}**. These results describe performance on the generated academic dataset, not on verified live catering quotations.")
        st.caption(f"Dataset: 500 synthetic booking records · Generation seed: {metadata['random_seed']} · Model: Multiple Linear Regression")

st.markdown('''<div class="footer"><b>WEDWISE · MACHINE LEARNING CASE STUDY 121</b><br>This is an academic cost estimator trained on synthetic data. The estimate is indicative only; actual catering prices depend on venue, location, vendor, taxes, service and final menu selection.</div>''',unsafe_allow_html=True)
