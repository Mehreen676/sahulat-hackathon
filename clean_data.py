"""
Sahulat Data Cleaning - FemHack 2026 (Saylani IT, AIDS-B, Basic)
Track: Data Cleaning (+ a Streamlit tool in app.py)

What this script does, in plain words:
  1. Loads the 3 messy files: bookings, customers, payments.
  2. Cleans them step by step (each step is printed and counted).
  3. Saves cleaned CSVs, 3 charts, and a summary report.

Run:  python clean_data.py
Input folder:  data/messy/   (falls back to ../incoming if not found)
Output folder: output/
"""
import os, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sahulat_tools import clean_area, clean_city, clean_method, parse_amount

HERE = os.path.dirname(os.path.abspath(__file__))
def find_data():
    for cand in [os.path.join(HERE, "data"), os.path.join(HERE, "..", "incoming", "extracted", "Sahulat_Data_Pack")]:
        if os.path.exists(os.path.join(cand, "messy", "bookings_messy.csv")):
            return cand
    raise FileNotFoundError("Messy data folder not found. Put the Sahulat_Data_Pack 'messy' folder inside data/")

DATA = find_data()
OUT = os.path.join(HERE, "output"); CHARTS = os.path.join(OUT, "charts")
os.makedirs(CHARTS, exist_ok=True)
report = []  # (file, step, rows_before, rows_after, note)

def load(name):
    path = os.path.join(DATA, "messy", name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing input file: {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)

# ---------------- CUSTOMERS ----------------
def clean_customers(df):
    n0 = len(df); s = n0
    df = df.drop_duplicates(); report.append(("customers", "Remove duplicate rows", s, len(df), f"{s-len(df)} duplicates removed")); s = len(df)
    df = df.drop_duplicates(subset=["customer_id"], keep="first"); report.append(("customers", "Remove duplicate customer_id", s, len(df), "one row per customer")); s = len(df)
    df["area"] = df["area"].apply(clean_area); df["city"] = df["city"].apply(clean_city)
    report.append(("customers", "Standardise area + city names", s, len(df), "' pechs ', 'KHI' -> 'PECHS', 'Karachi'"))
    missing_email = (df["email"].str.strip() == "").sum()
    df.loc[df["email"].str.strip() == "", "email"] = "not_provided@example.pk"
    report.append(("customers", "Fill missing emails", s, len(df), f"{missing_email} missing emails marked not_provided@example.pk"))
    df["full_name"] = df["full_name"].str.strip().str.title()
    df["signup_date"] = pd.to_datetime(df["signup_date"], format="mixed", dayfirst=True, errors="coerce").dt.date
    report.append(("customers", "Standardise names + signup dates", s, len(df), "all dates in YYYY-MM-DD"))
    return df

# ---------------- BOOKINGS ----------------
def clean_bookings(df, valid_customers):
    s = len(df)
    df = df.drop_duplicates(); report.append(("bookings", "Remove duplicate rows", s, len(df), f"{s-len(df)} duplicates removed")); s = len(df)
    df["area"] = df["area"].apply(clean_area)
    df["status"] = df["status"].str.strip().str.title()
    report.append(("bookings", "Standardise area + status", s, len(df), "'completed' -> 'Completed'"))
    for col in ["booked_at", "scheduled_for"]:
        df[col] = pd.to_datetime(df[col], format="mixed", dayfirst=True, errors="coerce")
    report.append(("bookings", "Fix mixed date formats", s, len(df), "'16/08/2025 19:00' and ISO dates -> one format"))
    df["quoted_price_pkr"] = df["quoted_price_pkr"].apply(parse_amount)
    bad = df["quoted_price_pkr"].isna() | (df["quoted_price_pkr"] <= 0) | (df["quoted_price_pkr"] > 25000)
    nbad = int(bad.sum())
    medians = df.loc[~bad].groupby("service_id")["quoted_price_pkr"].median()
    overall = df.loc[~bad, "quoted_price_pkr"].median()
    df.loc[bad, "quoted_price_pkr"] = df.loc[bad, "service_id"].map(medians).fillna(overall)
    report.append(("bookings", "Fix missing / negative / extreme prices", s, len(df), f"{nbad} bad prices replaced with that service's median price"))
    orphans = ~df["customer_id"].isin(valid_customers); norph = int(orphans.sum())
    df = df[~orphans]
    report.append(("bookings", "Remove orphan customer IDs", s, len(df), f"{norph} bookings pointed to customers that do not exist")); 
    df["booked_at"] = df["booked_at"].dt.strftime("%Y-%m-%d %H:%M"); df["scheduled_for"] = df["scheduled_for"].dt.strftime("%Y-%m-%d")
    df["quoted_price_pkr"] = df["quoted_price_pkr"].round(0).astype(int)
    return df

# ---------------- PAYMENTS ----------------
def clean_payments(df):
    s = len(df)
    df = df.drop_duplicates(); report.append(("payments", "Remove duplicate rows", s, len(df), f"{s-len(df)} duplicates removed")); s = len(df)
    df["method"] = df["method"].apply(clean_method)
    report.append(("payments", "Standardise payment methods", s, len(df), "'jazz cash' -> 'JazzCash'"))
    df["amount_pkr"] = df["amount_pkr"].apply(parse_amount)
    bad = df["amount_pkr"].isna() | (df["amount_pkr"] <= 0); nbad = int(bad.sum())
    df = df[~bad]
    report.append(("payments", "Convert text amounts + drop invalid", s, len(df), f"'1500 PKR' -> 1500; {nbad} invalid amounts dropped")); s = len(df)
    df["paid_at"] = pd.to_datetime(df["paid_at"], format="mixed", dayfirst=True, errors="coerce").dt.strftime("%Y-%m-%d %H:%M")
    df["amount_pkr"] = df["amount_pkr"].round(0).astype(int)
    report.append(("payments", "Standardise paid_at dates", s, len(df), "all dates in one format"))
    return df

def chart(series, title, xlabel, fname, color="#0e7a5f"):
    plt.figure(figsize=(8, 4.5)); series.plot(kind="bar", color=color)
    plt.title(title); plt.xlabel(xlabel); plt.ylabel("Count"); plt.xticks(rotation=30, ha="right"); plt.tight_layout()
    plt.savefig(os.path.join(CHARTS, fname), dpi=150); plt.close()

def main():
    try:
        customers_raw, bookings_raw, payments_raw = load("customers_messy.csv"), load("bookings_messy.csv"), load("payments_messy.csv")
    except FileNotFoundError as e:
        print("ERROR:", e); sys.exit(1)
    before = {"customers": len(customers_raw), "bookings": len(bookings_raw), "payments": len(payments_raw)}
    customers = clean_customers(customers_raw.copy())
    bookings = clean_bookings(bookings_raw.copy(), set(customers["customer_id"]))
    payments = clean_payments(payments_raw.copy())
    customers.to_csv(os.path.join(OUT, "customers_clean.csv"), index=False)
    bookings.to_csv(os.path.join(OUT, "bookings_clean.csv"), index=False)
    payments.to_csv(os.path.join(OUT, "payments_clean.csv"), index=False)

    chart(bookings["status"].value_counts(), "Bookings by Status (cleaned)", "Status", "chart1_bookings_by_status.png")
    chart(bookings["area"].value_counts(), "Bookings by Area (cleaned)", "Area", "chart2_bookings_by_area.png", "#b8860b")
    chart(payments["method"].value_counts(), "Payments by Method (cleaned)", "Method", "chart3_payments_by_method.png", "#205a8a")

    insights = [
        "Chart 1 insight: Completed is the biggest booking status, but Cancelled + No-Show together are a large share - Sahulat should send reminders before the slot.",
        "Chart 2 insight: Korangi and Gulistan-e-Johar bring the most bookings, so Sahulat should keep more providers available in those areas.",
        "Chart 3 insight: Payments are spread almost evenly across Raast, JazzCash, Easypaisa, Card and Cash - no single method can be removed.",
    ]
    rep = pd.DataFrame(report, columns=["file", "cleaning_step", "rows_before", "rows_after", "note"])
    rep.to_csv(os.path.join(OUT, "summary_report.csv"), index=False)
    with open(os.path.join(OUT, "insights.txt"), "w") as f:
        f.write("BEFORE -> AFTER rows\n")
        for k in before: f.write(f"{k}: {before[k]} -> {len({'customers':customers,'bookings':bookings,'payments':payments}[k])}\n")
        f.write("\n" + "\n".join(insights) + "\n")
    print("BEFORE -> AFTER:", {k: (before[k], len(v)) for k, v in [("customers",customers),("bookings",bookings),("payments",payments)]})
    print(rep.to_string(index=False)); print("\n".join(insights)); print("Done. Outputs in output/")

if __name__ == "__main__":
    main()
