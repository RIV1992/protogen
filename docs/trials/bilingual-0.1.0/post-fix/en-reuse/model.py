"""Existing illustrative model reused with its parameter-use defect corrected.

The original supplied_model.py remains intact. Only the exponent changes:
hard-coded 0.5 -> the argument k. Parameters are not fitted.
"""
import math


def concentration(t, k):
    """C(t) = 80 exp(-k t), C in mg/L, t in h, k in h^-1."""
    return 80 * math.exp(-k * t)
