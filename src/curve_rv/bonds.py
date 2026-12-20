"""Fixed-rate bond analytics: price, yield, duration, convexity, DV01.

Conventions: annual coupons (euro government bonds pay annually), maturity in whole years,
yields and coupons as decimals (0.03 = 3 %), price per 100 of face value, on a coupon date
(no accrued interest).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq


def _cashflows(coupon: float, years: int, face: float = 100.0):
    t = np.arange(1, years + 1, dtype=float)
    cf = np.full(years, coupon * face)
    cf[-1] += face
    return t, cf


def price(ytm: float, coupon: float, years: int, face: float = 100.0) -> float:
    t, cf = _cashflows(coupon, years, face)
    return float(np.sum(cf / (1 + ytm) ** t))


def yield_to_maturity(px: float, coupon: float, years: int, face: float = 100.0) -> float:
    """Solve price(y) = px for y (Brent's method)."""
    return brentq(lambda y: price(y, coupon, years, face) - px, -0.05, 1.0, xtol=1e-12)


def macaulay_duration(ytm: float, coupon: float, years: int) -> float:
    """Present-value-weighted average time to the cash flows, in years."""
    t, cf = _cashflows(coupon, years)
    pv = cf / (1 + ytm) ** t
    return float(np.sum(t * pv) / np.sum(pv))


def modified_duration(ytm: float, coupon: float, years: int) -> float:
    """-(1/P) dP/dy: % price change for a 1.00 change in yield."""
    return macaulay_duration(ytm, coupon, years) / (1 + ytm)


def convexity(ytm: float, coupon: float, years: int) -> float:
    """(1/P) d2P/dy2."""
    t, cf = _cashflows(coupon, years)
    pv = cf / (1 + ytm) ** t
    return float(np.sum(t * (t + 1) * pv) / (np.sum(pv) * (1 + ytm) ** 2))


def dv01(ytm: float, coupon: float, years: int, face: float = 100.0) -> float:
    """Price change for a 1 basis point fall in yield, per `face` of notional."""
    return modified_duration(ytm, coupon, years) * price(ytm, coupon, years, face) * 1e-4


def price_change_approx(ytm: float, coupon: float, years: int, dy: float) -> float:
    """Second-order Taylor approximation of the % price change: -D_mod*dy + 0.5*C*dy^2."""
    return -modified_duration(ytm, coupon, years) * dy + 0.5 * convexity(ytm, coupon, years) * dy**2


def dv01_neutral_ratio(short_leg: tuple, long_leg: tuple) -> float:
    """Notional of the short-maturity leg per 1 of long-maturity notional so that DV01s match.

    Each leg: (ytm, coupon, years). Used for curve trades (steepeners / flatteners) that
    bet on the slope, not on the level of rates.
    """
    return dv01(*long_leg) / dv01(*short_leg)
