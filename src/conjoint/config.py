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
TERMS = ["hulu", "noads", "annual"] + [f"p{p:.2f}" for p in PRICE_LEVELS[:-1]]

# Costs (assumptions)
VAR_COST = CFG["costs"]["var_cost"]
AD_REV_PER_HOUR = CFG["costs"]["ad_rev_per_hour"]
DISNEY_HOURS_SHARE = CFG["costs"]["disney_hours_share"]
HULU_COST = CFG["costs"]["hulu_cost"]

# Today's prices, keyed by (hulu, noads)
_cp = CFG["current_prices"]
CURRENT_PRICE = {(0, 0): _cp["disney_ads"], (0, 1): _cp["disney_no_ads"],
                 (1, 0): _cp["bundle_ads"], (1, 1): _cp["bundle_no_ads"]}

# Optimization grids
_o = CFG["optimization"]
STEP_CASE, STEP_JOINT = _o["step_case"], _o["step_joint"]
DISC_CASE = np.round(np.arange(0, _o["discount_max"] + 1e-4, _o["discount_step_case"]), 3)
DISC_JOINT = np.round(np.arange(0, _o["discount_max"] + 1e-4, _o["discount_step_joint"]), 3)
CASE2_MONTHLY, CASE3_BASE, GOOD_RANGE = _o["case2_monthly"], _o["case3_base"], _o["good_range"]

# Segments
K_RANGE = CFG["segments"]["k_range"]
KMEANS_SEEDS = CFG["segments"]["kmeans_seeds"]
MIN_SEGMENT = CFG["segments"]["min_segment"]

# Checks
HULU_COST_GRID = CFG["checks"]["hulu_cost_grid"]
BOOT_N, BOOT_SEED = CFG["checks"]["boot_n"], CFG["checks"]["boot_seed"]
