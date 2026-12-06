# Sahulat — Data Cleaning + Booking Cost Estimator
**FemHack 2026 · Saylani IT · AI & Data Science (Basic, AIDS-B) · Batch 16**
**Participant: Mehreen Zohair** · **Roll No: AI-900821** · Individual · 6 December 2026

> AI tools declaration (per hackathon rules): This project was built during the event with the help of an AI coding assistant (Muse). All code is explained below in simple words, and I can explain every part.

## Problem (Sahulat ke liye masla)
Sahulat ek Pakistani super-app hai jahan ghar wale services book karte hain. Lekin un ka data **ganda (messy)** hai: duplicate bookings, area ke naam har dafa alag tareeqe se likhe hue (` pechs `, `PECHS`, `dha`), dates mixed formats me, prices gayab ya ghalat (negative, 99,99,999), amounts text me (`1500 PKR`), aur aisi bookings jin ke customer exist hi nahi karte. Gande data par koi sahi report ya faisla nahi ban sakta.

## Solution — 2 hisse
1. **Data Cleaning (main track):** `clean_data.py` teeno messy files (bookings, customers, payments) ko saaf karke cleaned CSVs, 3 charts aur summary report banata hai.
2. **Booking Cost Estimator (tool):** `app.py` (Streamlit) — service chunein, PKR price range + andazan price + Sahulat policy ke mutabiq late-cancellation fee dekhein, estimate save karein (CSV me), aur cleaning results bhi dekhein/download karein.

## Cleaning steps (6+ steps, har step counted hai — summary_report.csv dekhein)
1. Duplicate rows aur duplicate IDs hataye — bookings 60, customers 25
2. Area/city names standardise — ` pechs ` → `PECHS`, `KHI` → `Karachi`
3. Status standardise — `completed` → `Completed`
4. Mixed date formats theek — `16/08/2025 19:00` aur ISO dates → ek hi format
5. Prices theek — missing/negative/extreme (99,99,999) prices usi service ke **median** price se replace; total 178 prices
6. Text amounts number me — `1500 PKR` → `1500`, `jazz cash` → `JazzCash`
7. Orphan bookings hatayi — 25 bookings aise customers ki thi jo exist nahi karte
8. Missing emails mark — 40 emails `not_provided@example.pk` likhe (jhooti email nahi banayi)

**Before → After:** Customers 1225 → 1200 · Bookings 8133 → 8048 · Payments 5088 → 5088 (koi duplicate nahi tha, sirf formats theek hue)

## 3 Charts — 1-line insights
1. **Bookings by Status:** Completed sab se zyada hai, lekin Cancelled + No-Show mila kar bara hissa hai — Sahulat ko slot se pehle reminder bhejna chahiye.
2. **Bookings by Area:** Korangi aur Gulistan-e-Johar se sab se zyada bookings — wahan providers zyada rakhne chahiye.
3. **Payments by Method:** Raast, JazzCash, Easypaisa, Card, Cash sab taqreeban barabar — koi method khatam nahi kiya ja sakta.

## Kaise chalayein (How to run)
```
pip install -r requirements.txt
python clean_data.py      # cleaned CSVs + charts + report -> output/
python test_cases.py      # 3 test cases, teeno PASS
streamlit run app.py      # Estimator + Results wali app
```

## Files
| File | Kaam |
|---|---|
| `clean_data.py` | Poori cleaning pipeline (main script) |
| `sahulat_tools.py` | Chhote helper functions: area/method saaf karna, amount parhna, late fee |
| `app.py` | Streamlit app — Estimator (Add/View/Save) + Cleaning Results |
| `test_cases.py` + `TEST_CASES.md` | 3 test cases: Normal, Invalid, Edge — teeno PASS |
| `output/` | Cleaned CSVs, 3 charts, flowchart, summary_report.csv, insights.txt |
| `data/messy/`, `data/clean/` | Hackathon ka diya hua Sahulat Data Pack (synthetic) |

## Error handling
- File na mile → saaf error message, crash nahi (`FileNotFoundError` handle hai)
- Amount text/empty ho → `None` return, program rukta nahi
- Negative hours fee me diye jayein → `ValueError` clear message ke sath
- Streamlit me services file na mile → error dikha kar ruk jata hai

## Viva ke liye — har cheez ek line me
- **Median kyun?** Ek bohat bari ghalat price (99,99,999) average ko kharab kar deti hai, median nahi hota.
- **Orphan kya hai?** Booking me customer_id hai lekin customers wali file me wo customer hai hi nahi.
- **Late fee kahan se aya?** Sahulat ki apni policy file se: 2 ghante se pehle free, Home Services par late fee PKR 200, Health/Education par koi nahi.
- **Duplicate kaise pakra?** Pandas ka `drop_duplicates()` — poori row ya sirf ID match ho to doosri copy hata deta hai.
