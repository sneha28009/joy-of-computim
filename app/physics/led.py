"""LED bandgap and knee-voltage calculations."""

from __future__ import annotations

import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import linregress

from app.constants import C, E, H
from app.physics.conversions import wavelength_nm_to_ev


def optical_bandgap_ev(wavelength_nm: float) -> float:
    """Approximate optical Eg as 1240/lambda(nm), not a bulk bandgap."""
    return wavelength_nm_to_ev(wavelength_nm)


def detect_knee(voltage: list[float], current_ma: list[float]) -> float:
    """Estimate knee voltage by maximum normalised I-V slope."""
    v = np.asarray(voltage, dtype=float)
    i = np.asarray(current_ma, dtype=float)
    valid = np.isfinite(v) & np.isfinite(i)
    v, i = v[valid], i[valid]
    if len(v) < 3:
        raise ValueError("At least three I-V points are required")
    order = np.argsort(v)
    v, i = v[order], i[order]
    dv = np.diff(v)
    di = np.diff(i)
    positive = dv > 0
    slopes = np.where(positive, di[positive] / dv[positive], 0.0)
    x = v[:-1][positive]
    if not len(slopes):
        raise ValueError("I-V voltage values must increase")
    index = int(np.argmax(slopes))
    return float((x[index] + v[index + 1]) / 2.0)


def planck_constant_from_leds(wavelength_nm: list[float], knee_v: list[float]) -> dict:
    """Linear fit of knee voltage against inverse wavelength."""
    x = 1.0 / (np.asarray(wavelength_nm) * 1e-9)
    y = np.asarray(knee_v)
    fit = linregress(x, y)
    h_est = fit.slope * E / C
    residuals = y - (fit.intercept + fit.slope * x)
    return {
        "h_estimate": float(h_est),
        "slope": float(fit.slope),
        "intercept": float(fit.intercept),
        "r_squared": float(fit.rvalue ** 2),
        "residuals": residuals.tolist(),
        "slope_uncertainty": float(fit.stderr),
    }
