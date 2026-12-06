"""Disney+ pricing conjoint (MKT 608, Group 9).

Quick start (in a notebook):
    from conjoint import load_study, block_a, block_b, block_c, block_d
    st = load_study()
"""
from .blocks import Study, block_a, block_b, block_c, block_d, load_study, plan_name

__all__ = ["Study", "load_study", "block_a", "block_b", "block_c", "block_d", "plan_name"]
