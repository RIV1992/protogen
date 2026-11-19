"""Existing illustrative model supplied for reuse. No fitted parameters."""
import math


def concentration(t, k):
    """C(t) = 80 exp(-k t), C in mg/L, t in h, k in h^-1."""
    return 80 * math.exp(-0.5 * t)
