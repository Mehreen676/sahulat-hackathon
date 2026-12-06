"""Sahulat - Booking Cost Estimator + Data Cleaning Results.

A small Streamlit app made for the Sahulat hackathon task.
Page 1 estimates the price of a booking and the late-cancellation fee.
Page 2 shows the results of cleaning the messy Sahulat data files.

Run:  streamlit run app.py
"""
import datetime
import os

import pandas as pd
import streamlit as st

from sahulat_tools import late_cancellation_fee

HERE = os.path.dirname(os.path.abspath(__file__))

st.set_page_config(page_title="Sahulat - Booking Cost Estimator", layout="wide")

# a little styling: green headings, a gradient header band and neat price cards
st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(160deg, #050505 0%, #101010 55%, #1a1508 100%); }
    .stApp p, .stApp label, div[data-testid="stWidgetLabel"] p, div[data-testid="stMarkdownContainer"] p { color: #f3e9cf; }
    section[data-testid="stSidebar"] { background: linear-gradient(180deg, #000000, #171204); border-right: 1px solid #d4af37; }
    section[data-testid="stSidebar"] * { color: #f3e9cf !important; }
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2 { color: #d4af37 !important; }
    h1 { color: #d4af37; border-bottom: 3px solid #d4af37; padding-bottom: 8px; letter-spacing: .5px; }
    h2, h3 { color: #e6c65c; }
    .head { background: linear-gradient(135deg, #191919, #2b2110); border: 1px solid #d4af37; border-radius: 12px;
            padding: 16px 20px; margin-bottom: 12px; box-shadow: 0 6px 20px rgba(212,175,55,.22); }
    .head p { margin: 0; color: #f7ead1; font-size: 1.02rem; }
    div[data-testid="stMetric"] { background: #141414; border: 1px solid #d4af37;
            border-top: 4px solid #d4af37; border-radius: 12px; padding: 12px 14px;
            box-shadow: 0 4px 14px rgba(0,0,0,.55); transition: transform .15s ease, box-shadow .15s ease; }
    div[data-testid="stMetric"]:hover { transform: translateY(-3px); box-shadow: 0 12px 26px rgba(212,175,55,.28); }
    div[data-testid="stMetricValue"] { color: #ffd968; font-weight: 800; }
    div[data-testid="stMetricLabel"] p { color: #cbb26a !important; }
    div.stButton > button, div.stDownloadButton > button { background: linear-gradient(135deg, #d4af37, #b8860b);
            color: #111111; border: 1px solid #f3d27a; border-radius: 10px; font-weight: 800;
            box-shadow: 0 4px 12px rgba(212,175,55,.35); }
    div.stButton > button:hover, div.stDownloadButton > button:hover { background: #f3d27a; color: #111111; }
    div[data-testid="stExpander"] { background: rgba(255,255,255,.06); border: 1px solid rgba(212,175,55,.4); border-radius: 10px; }
    div[data-testid="stAlert"] { border-radius: 10px; }
    .stApp [data-testid="stCaptionContainer"] p { color: #bfa75f; }
    input[type="range"] { accent-color: #d4af37; }
    .stApp h1 { color: #f2cd5c !important; text-shadow: 0 0 16px rgba(212,175,55,.35); }
    .stApp h2, .stApp h3 { color: #eec95e !important; }
    header[data-testid="stHeader"] { background-color: #050505 !important; }
    [data-testid="stToolbar"] *, [data-testid="stAppDeployButton"] * { color: #d4af37 !important; }
    [data-testid="stHeader"] * { color: #d4af37 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.title("Sahulat")
page = st.sidebar.radio("Menu", ["Booking Cost Estimator", "Data Cleaning Results", "Dashboard"])
st.sidebar.write(
    "Cancellation policy: free up to 2 hours before the slot. "
    "After that, Home Services have a late fee of PKR 200. "
    "Health and Education have no fee."
)

if page == "Booking Cost Estimator":
    st.title("Sahulat - Booking Cost Estimator")
    st.markdown(
        '<div class="head"><p>Sahulat is a home-services app for Pakistan. '
        "Use this tool to check what a booking will cost, including the "
        "late-cancellation fee from Sahulat's own policy.</p></div>",
        unsafe_allow_html=True,
    )

    services_path = os.path.join(HERE, "data", "clean", "services.csv")
    if not os.path.exists(services_path):
        st.error("services.csv not found in data/clean. Please check the data files.")
        st.stop()
    services = pd.read_csv(services_path)

    with st.container(border=True):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Category", sorted(services["category"].unique()))
        options = services[services["category"] == category]
        with col2:
            name = st.selectbox("Service", options["service_name"])
        hours = st.slider("Hours before the slot (for cancellation)", 0.0, 24.0, 5.0, 0.5)

    row = services[services["service_name"] == name].iloc[0]
    try:
        fee = late_cancellation_fee(row["category"], hours)
    except ValueError as e:
        st.error(str(e))
        fee = 0
    mid = int((row["min_price_pkr"] + row["max_price_pkr"]) / 2)

    st.subheader(name + " - price estimate")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Minimum", f"PKR {int(row['min_price_pkr']):,}")
    c2.metric("Maximum", f"PKR {int(row['max_price_pkr']):,}")
    c3.metric("Mid price", f"PKR {mid:,}")
    c4.metric("Late fee", f"PKR {fee:,}", delta="FREE" if fee == 0 else "fee applies")

    choice = st.radio("Use this price for the total:",
                      ["Minimum", "Mid price", "Maximum"], index=1, horizontal=True)
    prices = {"Minimum": int(row["min_price_pkr"]), "Mid price": mid,
              "Maximum": int(row["max_price_pkr"])}
    chosen = prices[choice]
    st.success(f"Total estimate: PKR {chosen + fee:,}")

    with st.expander("How is the late fee decided?"):
        st.write(
            "From Sahulat's policy file: cancelling 2 hours or more before the slot is free. "
            "Cancelling later costs PKR 200 for Home Services. Health and Education bookings "
            "have no late fee. Try the slider: at 5 hours the fee is 0, at 1 hour it becomes 200 "
            "for a home service."
        )

    est_file = os.path.join(HERE, "output", "estimates.csv")
    os.makedirs(os.path.dirname(est_file), exist_ok=True)
    if st.button("Save this estimate"):
        rec = {"saved_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
               "service": name, "category": row["category"],
               "min_pkr": int(row["min_price_pkr"]), "max_pkr": int(row["max_price_pkr"]),
               "mid_pkr": mid, "price_used": choice, "late_fee_pkr": fee,
               "total_pkr": chosen + fee}
        pd.DataFrame([rec]).to_csv(est_file, mode="a",
                                    header=not os.path.exists(est_file), index=False)
        st.success("Saved. Your saved estimates are shown below.")

    if os.path.exists(est_file):
        st.subheader("Saved estimates")
        st.dataframe(pd.read_csv(est_file), use_container_width=True)

elif page == "Data Cleaning Results":
    st.title("Data Cleaning Results")
    st.markdown(
        '<div class="head"><p>The three messy Sahulat files (bookings, customers, payments) '
        "were cleaned in Python with pandas. This page shows the counts before and after, "
        "the steps, and the charts.</p></div>",
        unsafe_allow_html=True,
    )

    out = os.path.join(HERE, "output")
    rep = os.path.join(out, "summary_report.csv")
    if not os.path.exists(rep):
        st.warning("No results yet. First run:  python clean_data.py")
        st.stop()

    m1, m2, m3 = st.columns(3)
    m1.metric("Customers", "1,225 to 1,200", delta="-25 removed", delta_color="off")
    m2.metric("Bookings", "8,133 to 8,048", delta="-85 removed", delta_color="off")
    m3.metric("Payments", "5,088 to 5,088", delta="formats fixed", delta_color="off")

    st.subheader("Cleaning steps")
    st.dataframe(pd.read_csv(rep), use_container_width=True)

    ins = os.path.join(out, "insights.txt")
    if os.path.exists(ins):
        st.subheader("What the charts tell us")
        for line in open(ins).read().strip().splitlines():
            if line.strip():
                st.write("- " + line.strip())

    st.subheader("Charts")
    cols = st.columns(3)
    charts = [("chart1_bookings_by_status.png", "Bookings by status"),
              ("chart2_bookings_by_area.png", "Bookings by area"),
              ("chart3_payments_by_method.png", "Payments by method")]
    for col, (img, cap) in zip(cols, charts):
        p = os.path.join(out, "charts", img)
        if os.path.exists(p):
            col.image(p, caption=cap, use_container_width=True)

    flow = os.path.join(out, "flowchart.png")
    if os.path.exists(flow):
        with st.expander("Flowchart - how the cleaning program works"):
            st.image(flow, use_container_width=True)

    st.subheader("Cleaned files")
    d1, d2, d3 = st.columns(3)
    for col, f in zip([d1, d2, d3], ["customers_clean.csv", "bookings_clean.csv", "payments_clean.csv"]):
        p = os.path.join(out, f)
        if os.path.exists(p):
            col.download_button("Download " + f, open(p, "rb"), file_name=f)

else:
    st.title("Sahulat - Dashboard")
    st.markdown(
        '<div class="head"><p>One view of all three cleaned files together: '
        "customers, bookings and payments.</p></div>",
        unsafe_allow_html=True,
    )
    out = os.path.join(HERE, "output")
    need = ["customers_clean.csv", "bookings_clean.csv", "payments_clean.csv"]
    if not all(os.path.exists(os.path.join(out, f)) for f in need):
        st.warning("No cleaned files yet. First run:  python clean_data.py")
        st.stop()
    cust = pd.read_csv(os.path.join(out, "customers_clean.csv"))
    book = pd.read_csv(os.path.join(out, "bookings_clean.csv"))
    pay = pd.read_csv(os.path.join(out, "payments_clean.csv"))

    revenue = pay["amount_pkr"].sum()
    completed = (book["status"] == "Completed").sum()
    comp_rate = completed / len(book) * 100
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Customers", f"{len(cust):,}")
    k2.metric("Total Bookings", f"{len(book):,}")
    k3.metric("Total Revenue", f"PKR {revenue / 1e7:.2f} Cr")
    k4.metric("Avg Booking Price", f"PKR {book['quoted_price_pkr'].mean():,.0f}")
    k5, k6, k7, k8 = st.columns(4)
    k5.metric("Completed Bookings", f"{completed:,}")
    k6.metric("Completion Rate", f"{comp_rate:.1f}%")
    k7.metric("Total Payments", f"{len(pay):,}")
    k8.metric("Providers Used", f"{book['provider_id'].nunique():,}")
    st.caption(f"Exact total revenue from payments: PKR {revenue:,.0f}")

    st.subheader("Bookings")
    r1, r2 = st.columns(2)
    r1.write("Bookings by status")
    r1.bar_chart(book["status"].value_counts(), color="#d4af37")
    r2.write("Bookings by area (top 8)")
    r2.bar_chart(book["area"].value_counts().head(8), color="#d4af37")

    st.subheader("Money")
    r3, r4 = st.columns(2)
    r3.write("Payments by method")
    r3.bar_chart(pay["method"].value_counts(), color="#d4af37")
    merged = pay.merge(book[["booking_id", "area"]], on="booking_id", how="left")
    r4.write("Revenue by area (top 8)")
    r4.bar_chart(merged.groupby("area")["amount_pkr"].sum().sort_values(ascending=False).head(8), color="#d4af37")

    st.subheader("Trend and Top Services")
    r5, r6 = st.columns(2)
    book["booked_at"] = pd.to_datetime(book["booked_at"], errors="coerce")
    monthly = book.dropna(subset=["booked_at"]).set_index("booked_at").resample("ME").size()
    r5.write("Bookings per month")
    r5.line_chart(monthly, color="#d4af37")
    svc_path = os.path.join(HERE, "data", "clean", "services.csv")
    top = book["service_id"].value_counts().head(5)
    if os.path.exists(svc_path):
        names = pd.read_csv(svc_path).set_index("service_id")["service_name"]
        top.index = [names.get(s, s) for s in top.index]
    r6.write("Top 5 services by bookings")
    r6.bar_chart(top, color="#d4af37")

    st.subheader("Main points")
    st.write(f"- Completed bookings are {comp_rate:.1f}% of all bookings; "
             f"Cancelled + No-Show together are {(book['status'].isin(['Cancelled', 'No-Show']).mean() * 100):.1f}% - reminders before the slot can reduce these.")
    st.write(f"- {book['area'].value_counts().idxmax()} is the busiest area with "
             f"{book['area'].value_counts().max():,} bookings.")
    st.write(f"- {pay['method'].value_counts().idxmax()} is the most used payment method; "
             "all six methods are used almost equally.")
    st.write(f"- Total money received through payments: PKR {revenue:,.0f}.")

st.divider()
st.caption("Sahulat - FemHack 2026, Saylani IT. Made with Python and Streamlit.")