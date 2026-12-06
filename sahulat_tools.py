"""Shared helper functions for the Sahulat hackathon project.
Used by both clean_data.py (data cleaning track) and app.py (Streamlit tool).
"""
import re

# Canonical Karachi area names used by Sahulat
AREA_MAP = {
    "clifton": "Clifton", "dha": "DHA", "pechs": "PECHS", "saddar": "Saddar",
    "korangi": "Korangi", "lyari": "Lyari", "malir": "Malir",
    "nazimabad": "Nazimabad", "north nazimabad": "North Nazimabad",
    "gulshan-e-iqbal": "Gulshan-e-Iqbal", "gulistan-e-johar": "Gulistan-e-Johar",
    "fb area": "FB Area",
}

METHOD_MAP = {
    "jazz cash": "JazzCash", "jazzcash": "JazzCash", "easypaisa": "Easypaisa",
    "raast": "Raast", "card": "Card", "cash on service": "Cash on Service",
    "sahulat wallet": "Sahulat Wallet",
}

def clean_area(value):
    """'  pechs ' / 'PECHS' / 'PeChs' -> 'PECHS'. Unknown areas are title-cased."""
    if value is None:
        return ""
    key = str(value).strip().lower()
    return AREA_MAP.get(key, str(value).strip().title())

def clean_city(value):
    """'KHI' is the same city as 'Karachi'."""
    v = str(value).strip()
    return "Karachi" if v.upper() in ("KHI", "KARACHI") else v.title()

def clean_method(value):
    """'jazz cash' and 'JazzCash' are the same payment method."""
    key = str(value).strip().lower()
    return METHOD_MAP.get(key, str(value).strip().title())

def parse_amount(value):
    """Turn text amounts like '1,500 PKR' into the number 1500.0.
    Returns None for empty / non-numeric input instead of crashing."""
    if value is None:
        return None
    text = str(value).replace("PKR", "").replace(",", "").strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None

def late_cancellation_fee(category, hours_before_slot):
    """Sahulat policy (sahulat_policies_faq.md):
    Free cancellation up to 2 hours before the slot.
    Late fee = PKR 200 for Home Services only; none for Health / Education."""
    try:
        hours = float(hours_before_slot)
    except (TypeError, ValueError):
        raise ValueError("Hours must be a number, e.g. 1.5")
    if hours < 0:
        raise ValueError("Hours cannot be negative")
    if hours >= 2:
        return 0
    return 200 if category == "Home Services" else 0
