"""Loads config.toml (repo root) into the constants every module uses.

Change numbers in config.toml, not here.
"""
import tomllib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
with open(ROOT / "config.toml", "rb") as f:
    CFG = tomllib.load(f)

DATA_FILE = ROOT / CFG["data"]["responses"]
OUTPUTS = ROOT / "outputs"

# Survey design
THRESHOLD = CFG["survey"]["threshold"]
THRESHOLD_ALT = CFG["survey"]["threshold_alt"]
PRICE_LEVELS = np.array(CFG["survey"]["price_levels"])
PMIN, PMAX = PRICE_LEVELS[0], PRICE_LEVELS[-1]
WEEKS_PER_MONTH = CFG["survey"]["weeks_per_month"]
HOURS_MAP = CFG["survey"]["hours_map"]
WTP_FROM = CFG["survey"]["wtp_from"]
TERMS = ["hulu", "noads", "annual"] + [f"p{p:.2f}" for p in PRICE_LEVELS[:-1]]

# Ad revenue (assumptions). No costs: the analysis maximises revenue.
_ad = CFG["ad_revenue"]
AD_MINUTES_PER_HOUR, ADS_PER_MINUTE, CPM = _ad["ad_minutes_per_hour"], _ad["ads_per_minute"], _ad["cpm"]
AD_REV_PER_HOUR = AD_MINUTES_PER_HOUR * ADS_PER_MINUTE * CPM / 1000     # $ of ads per viewing hour

# Today's prices, keyed by (hulu, noads)
_cp = CFG["current_prices"]
CURRENT_PRICE = {(0, 0): _cp["disney_ads"], (0, 1): _cp["disney_no_ads"],
                 (1, 0): _cp["bundle_ads"], (1, 1): _cp["bundle_no_ads"]}
CURRENT_ANNUAL_DISCOUNT = round(1 - _cp["annual_per_year"] / (12 * _cp["disney_no_ads"]), 4)   # ~16.6%
CURRENT_HULU_UPCHARGE = round(_cp["bundle_ads"] - _cp["disney_ads"], 2)                         # $0.50 on both tiers

# Optimization grids
_o = CFG["optimization"]
STEP_CASE, STEP_JOINT = _o["step_case"], _o["step_joint"]
DISC_CASE = np.round(np.arange(0, _o["discount_max"] + 1e-4, _o["discount_step_case"]), 3)
DISC_JOINT = np.round(np.arange(0, _o["discount_max"] + 1e-4, _o["discount_step_joint"]), 3)
