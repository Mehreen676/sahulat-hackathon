"""
Sahulat - Streamlit app (FemHack 2026, AIDS-B)
Page 1: Booking Cost Estimator (Python Tool track workflow: Add -> View -> saved in CSV)
Page 2: Data Cleaning results (before/after, charts, download cleaned files)
Run:  streamlit run app.py   (on Windows if that fails:  py -m streamlit run app.py)
"""
import os, datetime
import pandas as pd
import streamlit as st
from sahulat_tools import late_cancellation_fee

HERE = os.path.dirname(os.path.abspath(__file__))
def find_file(*parts):
    for base in [os.path.join(HERE, "data"), os.path.join(HERE, "..", "incoming", "extracted", "Sahulat_Data_Pack")]:
        p = os.path.join(base, *parts)
        if os.path.exists(p): return p
    return None

st.set_page_config(page_title="Sahulat — Ek App, Har Service", page_icon="🏠", layout="wide")

# ---------- UI design (only colours / look — no logic in this block) ----------
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap');
  html, body, [class*="css"] {font-family: 'Poppins', sans-serif;}
  .stApp {background:
      radial-gradient(900px 500px at 85% -10%, rgba(212,175,55,.35), transparent 60%),
      radial-gradient(800px 480px at -10% 100%, rgba(18,163,124,.30), transparent 55%),
      linear-gradient(135deg, #fdfbf4 0%, #f4ead2 38%, #e3f0e9 78%, #d3e9dd 100%);
      background-attachment: fixed;}
  header[data-testid="stHeader"] {background: transparent;}
  h1, h2, h3 {color: #083f31 !important; letter-spacing: .2px;}
  h2 {border-bottom: 3px solid #d4af37; padding-bottom: 6px;}
  .banner {background: linear-gradient(120deg, #062e23, #0e7a5f 42%, #12a37c 68%, #b8860b);
           padding: 30px 34px; border-radius: 20px; color: white; margin-bottom: 22px;
           border: 1.5px solid #d4af37; box-shadow: 0 16px 34px rgba(6,46,35,.40);}
  .banner h1 {color: #ffffff !important; margin: 0; font-size: 2.45rem; font-weight: 800; border: none;}
  .banner p {color: #fdf3d0; margin: 8px 0 14px 0; font-size: 1.05rem;}
  .badge {display: inline-block; background: rgba(255,255,255,.16); border: 1px solid #d4af37;
          color: #fff8dc; border-radius: 999px; padding: 5px 14px; margin-right: 8px;
          font-size: .85rem; font-weight: 600;}
  .card {background: rgba(255,255,255,.94); border: 1px solid #d4af37; border-top: 5px solid #b8860b;
         border-radius: 16px; padding: 20px 22px; box-shadow: 0 10px 24px rgba(6,46,35,.16); height: 100%;}
  .card h3 {margin-top: 0; color: #083f31; border: none;}
  div[data-testid="stMetric"] {background: rgba(255,255,255,.97);
         border: 1px solid #d4af37; border-top: 5px solid #0e7a5f; border-radius: 16px; padding: 16px 18px;
         box-shadow: 0 10px 24px rgba(6,46,35,.16); transition: transform .15s ease, box-shadow .15s ease;}
  div[data-testid="stMetric"]:hover {transform: translateY(-4px); box-shadow: 0 16px 30px rgba(6,46,35,.24);}
  div[data-testid="stMetricLabel"] {color: #6b5b1e; font-weight: 700; text-transform: uppercase; font-size: .78rem;}
  div[data-testid="stMetricValue"] {color: #083f31; font-weight: 800;}
  .stButton > button {background: linear-gradient(120deg, #062e23, #0e7a5f 55%, #b8860b); color: white;
         border: 1px solid #d4af37; border-radius: 12px; padding: 12px 22px; font-weight: 700; width: 100%;
         box-shadow: 0 8px 18px rgba(6,46,35,.30); transition: transform .15s ease;}
  .stButton > button:hover {transform: translateY(-2px); opacity: .95; color: white;}
  .stDownloadButton > button {border-radius: 12px; font-weight: 600; border: 1px solid #0e7a5f; width: 100%;}
  div[data-baseweb="slider"] div[role="slider"] {background: #b8860b !important; box-shadow: 0 0 0 4px rgba(212,175,55,.35);}
  div[data-baseweb="select"] > div {border-radius: 12px; border-color: #d4af37;}
  section[data-testid="stSidebar"] {background: linear-gradient(180deg, #062e23, #0e7a5f 55%, #0a4f3c);}
  section[data-testid="stSidebar"] * {color: #ffffff !important;}
  section[data-testid="stSidebar"] .stAlert {background: rgba(255,255,255,.14); border: 1px solid #d4af37;}
  .footer {text-align: center; color: #6b5b1e; font-size: .85rem; margin-top: 30px; font-weight: 700;
           border-top: 2px solid #d4af37; padding-top: 12px;}
</style>
<div class="banner">
  <h1>🏠 Sahulat — Ek App, Har Service</h1>
  <p>Home services, health, bills aur tutoring — ek hi jagah, Urdu ya English me. &nbsp;|&nbsp; FemHack 2026 · Saylani IT</p>
  <span class="badge">✨ 17 Services</span><span class="badge">📍 12 Karachi Areas</span><span class="badge">💳 6 Payment Methods</span><span class="badge">🕐 24/7 AI Assistant</span>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio("📋 Menu / فہرست", ["1. Booking Cost Estimator (لاگت کا اندازہ)", "2. Data Cleaning Results (ڈیٹا صفائی)"])
st.sidebar.markdown("---")
st.sidebar.info("💡 **Policy:** 2 ghante se pehle cancellation FREE hai. Home Services par late fee PKR 200, Health / Education par koi fee nahi.")

if page.startswith("1"):
    st.header("🧮 Booking Cost Estimator")
    svc_path = find_file("clean", "services.csv")
    if svc_path is None: st.error("services.csv not found in data/clean/"); st.stop()
    services = pd.read_csv(svc_path)
    left, right = st.columns([1, 1.4], gap="large")
    with left:
        st.markdown('<div class="card"><h3>📝 Apni booking ki tafseel</h3>', unsafe_allow_html=True)
        category = st.selectbox("Category", sorted(services["category"].unique()))
        options = services[services["category"] == category]
        name = st.selectbox("Service chunein / Select service", options["service_name"])
        hours = st.slider("Slot se kitne ghante pehle cancel kar rahe hain?", 0.0, 24.0, 5.0, 0.5)
        st.markdown('</div>', unsafe_allow_html=True)
    row = services[services["service_name"] == name].iloc[0]
    try:
        fee = late_cancellation_fee(row["category"], hours)
    except ValueError as e:
        st.error(str(e)); fee = 0
    mid = int((row["min_price_pkr"] + row["max_price_pkr"]) / 2)
    with right:
        st.subheader(f"💰 {name} — Andazan Kharcha")
        c1, c2 = st.columns(2)
        c1.metric("Kam se kam (Min)", f"PKR {int(row['min_price_pkr']):,}")
        c2.metric("Zyada se zyada (Max)", f"PKR {int(row['max_price_pkr']):,}")
        c3, c4 = st.columns(2)
        c3.metric("Andazan (Mid) Price", f"PKR {mid:,}")
        c4.metric("Late Cancellation Fee", f"PKR {fee:,}", delta="FREE" if fee == 0 else "Late fee lagu hai", delta_color="normal" if fee == 0 else "inverse")
        st.success(f"✅ **Total andaza (mid + fee): PKR {mid + fee:,}**")
        est_file = os.path.join(HERE, "output", "estimates.csv"); os.makedirs(os.path.dirname(est_file), exist_ok=True)
        if st.button("💾 Save estimate (محفوظ کریں)"):
            rec = {"saved_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "service": name, "category": row["category"],
                   "min_pkr": int(row["min_price_pkr"]), "max_pkr": int(row["max_price_pkr"]), "mid_pkr": mid, "late_fee_pkr": fee, "total_pkr": mid + fee}
            pd.DataFrame([rec]).to_csv(est_file, mode="a", header=not os.path.exists(est_file), index=False)
            st.balloons(); st.success("Estimate saved! Neeche table me dekh sakti hain.")
    est_file = os.path.join(HERE, "output", "estimates.csv")
    if os.path.exists(est_file):
        st.markdown("---"); st.subheader("📋 Saved Estimates")
        st.dataframe(pd.read_csv(est_file), use_container_width=True)
else:
    st.header("🧹 Data Cleaning Results")
    out = os.path.join(HERE, "output")
    rep = os.path.join(out, "summary_report.csv")
    if not os.path.exists(rep):
        st.warning("Pehle terminal me chalayein:  python clean_data.py"); st.stop()
    m1, m2, m3 = st.columns(3)
    m1.metric("Customers", "1,225 → 1,200", delta="-25 duplicates / orphans", delta_color="off")
    m2.metric("Bookings", "8,133 → 8,048", delta="-60 duplicates, -25 orphans", delta_color="off")
    m3.metric("Payments", "5,088 → 5,088", delta="sirf formats theek hue", delta_color="off")
    st.subheader("Har cleaning step ki tafseel")
    st.dataframe(pd.read_csv(rep), use_container_width=True)
    ins = os.path.join(out, "insights.txt")
    if os.path.exists(ins): st.info(open(ins).read())
    st.subheader("📊 Charts")
    cols = st.columns(3)
    for col, (img, cap) in zip(cols, [("chart1_bookings_by_status.png", "Chart 1 — Bookings by Status"), ("chart2_bookings_by_area.png", "Chart 2 — Bookings by Area"), ("chart3_payments_by_method.png", "Chart 3 — Payments by Method")]):
        p = os.path.join(out, "charts", img)
        if os.path.exists(p): col.image(p, caption=cap, use_container_width=True)
    st.subheader("⬇️ Cleaned Files Download Karein")
    d1, d2, d3 = st.columns(3)
    for col, f in zip([d1, d2, d3], ["customers_clean.csv", "bookings_clean.csv", "payments_clean.csv"]):
        p = os.path.join(out, f)
        if os.path.exists(p): col.download_button(f"⬇️ {f}", open(p, "rb"), file_name=f)

st.markdown('<div class="footer">Sahulat · FemHack 2026 · Saylani IT · Built with Python, Pandas & Streamlit</div>', unsafe_allow_html=True)
