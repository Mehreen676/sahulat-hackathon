# Sahulat — Data Cleaning + Booking Cost Estimator
**FemHack 2026 · Saylani IT · AI & Data Science (Basic, AIDS-B) · Batch 16**
**Participant: Mehreen Zohair** · **Roll No: AI-900821** · Individual · 6 December 2026

> **Declaration:** I used an AI coding assistant (Muse) only as a support tool while building this project during the event, which the task paper allows. I ran and tested all the code myself on my own laptop, and I can explain every part of it.

## The Problem for Sahulat
Sahulat is a proposed Pakistani super app where households book everyday services. But its data is **messy**: duplicate bookings, area names written differently every time (` pechs `, `PECHS`, `dha`), dates in mixed formats, prices missing or wrong (negative, or 9,999,999), amounts stored as text (`1500 PKR`), and bookings whose customers do not exist at all. No correct report or decision can be made on dirty data.

## The Solution — 2 Parts
1. **Data Cleaning (main track):** `clean_data.py` cleans all three messy files (bookings, customers, payments) and produces cleaned CSVs, 3 charts, and a summary report.
2. **Booking Cost Estimator (tool track):** `app.py` (Streamlit) — pick a service and see its PKR price range, an estimated mid price, and the late-cancellation fee according to Sahulat's own policy. Estimates can be saved to a CSV file, and the cleaning results can also be viewed and downloaded in the same app.

## Cleaning Steps (6+ steps, every step counted — see summary_report.csv)
1. Removed duplicate rows and duplicate IDs — bookings 60, customers 25
2. Standardised area and city names — ` pechs ` → `PECHS`, `KHI` → `Karachi`
3. Standardised booking status — `completed` → `Completed`
4. Fixed mixed date formats — `16/08/2025 19:00` and ISO dates → one single format
5. Fixed prices — missing / negative / extreme (9,999,999) prices replaced with the **median** price of the same service; 178 prices fixed in total
6. Converted text amounts to numbers — `1500 PKR` → `1500`, and `jazz cash` → `JazzCash`
7. Removed orphan bookings — 25 bookings pointed to customers that do not exist
8. Marked missing emails — 40 emails marked as `not_provided@example.pk` (no fake emails were invented)

**Before → After:** Customers 1225 → 1200 · Bookings 8133 → 8048 · Payments 5088 → 5088 (no duplicates were found in payments; only formats were fixed)

## 3 Charts — One-Line Insights
1. **Bookings by Status:** Completed is the biggest status, but Cancelled + No-Show together make up a large share — Sahulat should send a reminder before the booked slot.
2. **Bookings by Area:** Korangi and Gulistan-e-Johar bring the most bookings — Sahulat should keep more providers available in those areas.
3. **Payments by Method:** Raast, JazzCash, Easypaisa, Card and Cash are all used almost equally — no payment method can be removed.

## How to Run
```
pip install -r requirements.txt
python clean_data.py      # cleaned CSVs + charts + report -> output/
python test_cases.py      # 3 test cases, all PASS
streamlit run app.py      # the Estimator + Results app
```
Note: on some Windows laptops the `python` command opens the Microsoft Store. In that case use `py` instead of `python`, and `py -m streamlit run app.py` for the app.

## Files
| File | Purpose |
|---|---|
| `clean_data.py` | The full cleaning pipeline (main script) |
| `sahulat_tools.py` | Small helper functions: cleaning area/method names, reading amounts, late fee |
| `app.py` | Streamlit app — Estimator (Add / View / Save) + Cleaning Results |
| `test_cases.py` + `TEST_CASES.md` | 3 test cases: Normal, Invalid, Edge — all PASS |
| `output/` | Cleaned CSVs, 3 charts, flowchart, summary_report.csv, insights.txt |
| `data/messy/`, `data/clean/` | The Sahulat Data Pack provided by the hackathon (synthetic data) |

## Error Handling
- Input file missing → a clear error message, no crash (`FileNotFoundError` is handled)
- Amount empty or in text form → returns `None`, the program does not stop
- Negative hours given for the fee → a `ValueError` with a clear message
- Services file missing in Streamlit → an error is shown and the app stops safely

## For the Viva — Every Idea in One Line
- **Why the median?** One huge wrong price (9,999,999) destroys an average, but it does not affect the median.
- **What is an orphan?** A booking whose customer_id exists in the bookings file, but that customer does not exist in the customers file.
- **Where did the late fee come from?** From Sahulat's own policy file: free cancellation up to 2 hours before the slot, a PKR 200 late fee for Home Services only, and no fee for Health or Education.
- **How were duplicates caught?** With pandas `drop_duplicates()` — if a full row or just the ID matches, the extra copy is removed.
