"""Read the Google Form export: one row per respondent, one long table of card ratings."""
import re

import numpy as np
import pandas as pd

from .config import HOURS_MAP


def find_col(cols, *keys):
    for c in cols:
        if all(k in c.lower() for k in keys):
            return c
    return None


def parse_card(header):
    """Conjoint card columns look like '... Disney+ only · With ads ... Month to month · $9.99/mo'."""
    h = header.lower()
    price = re.search(r"\$(\d+(?:\.\d+)?)", header)
    is_card = "disney+" in h and "ads" in h and ("month to month" in h or "12-month" in h)
    if not (price and is_card):
        return None
    return {"hulu": int("hulu" in h), "noads": int("no ads" in h),
            "annual": int("12-month" in h), "price": float(price.group(1))}


def load(path):
    raw = pd.read_csv(path, dtype=str)
    cards = {c: a for c in raw.columns if (a := parse_card(c))}
    cols = raw.columns
    resp = pd.DataFrame({"rid": [f"R{i + 1:02d}" for i in range(len(raw))]})
    fields = {
        "age": ("how old",), "status": ("best describes you",), "current_plan": ("which disney+ plan",),
        "price_up_reaction": ("went up by $2",), "student": ("student",), "kids": ("children",),
        "hours_raw": ("think of the streaming service",), "months_stated": ("how many months a year",),
        "months_actual": ("how many months have you been subscribed",),
    }
    for k, keys in fields.items():
        c = find_col(cols, *keys)
        resp[k] = raw[c].str.strip() if c else np.nan
    norm = lambda s: str(s).lower().replace("–", "-").replace("—", "-").strip()
    resp["hours"] = resp["hours_raw"].map(lambda s: HOURS_MAP.get(norm(s), np.nan))
    for k in ("months_stated", "months_actual"):
        resp[k] = pd.to_numeric(resp[k], errors="coerce").clip(0, 12)
    resp["months"] = resp["months_actual"].fillna(resp["months_stated"])   # actual behaviour if collected

    long = pd.concat([
        pd.DataFrame({"rid": resp["rid"], "rating": pd.to_numeric(raw[c], errors="coerce").clip(1, 100), **a})
        for c, a in cards.items()], ignore_index=True)
    return resp, long, len(cards)
