"""Curve fitting and uncertainty helpers."""

from __future__ import annotations

import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import linregress


def linear_fit(x: list[float], y: list[float]) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    if len(x) < 2:
        raise ValueError("At least two valid points are required")
    fit = linregress(x, y)
    predicted = fit.intercept + fit.slope * x
    residuals = y - predicted
    rmse = float(np.sqrt(np.mean(residuals ** 2)))
    n = len(x)
    se = rmse
    x_mean = np.mean(x)
    sx = float(np.sqrt(np.sum((x - x_mean) ** 2)))
    confidence = 1.96 * se * np.sqrt(1 / n + (x - x_mean) ** 2 / (sx ** 2))
    return {
        "slope": float(fit.slope),
        "intercept": float(fit.intercept),
        "slope_uncertainty": float(fit.stderr),
        "r_squared": float(fit.rvalue ** 2),
        "rmse": rmse,
        "residuals": residuals.tolist(),
        "predicted": predicted.tolist(),
        "confidence_lower": (predicted-confidence).tolist(),
        "confidence_upper": (predicted+confidence).tolist(),
        "n_valid": n,
        "n_flagged": int((~np.isfinite(np.asarray([*x, *y]))).sum()),
    }


def polynomial_fit(x: list[float], y: list[float], degree: int = 2) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    valid = np.isfinite(x) & np.isfinite(y)
    coeffs = np.polyfit(x[valid], y[valid], degree)
    predicted = np.polyval(coeffs, x[valid])
    residuals = y[valid] - predicted
    ss_res = np.sum(residuals ** 2)
    ss_tot = np.sum((y[valid] - np.mean(y[valid])) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot else 1.0
    return {"coefficients": coeffs.tolist(), "r_squared": float(r2),
            "rmse": float(np.sqrt(np.mean(residuals**2))),
            "predicted": predicted.tolist(), "residuals": residuals.tolist()}


def exponential_fit(x: list[float], y: list[float]) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    valid = np.isfinite(x) & np.isfinite(y) & (y > 0)
    popt, pcov = curve_fit(lambda t, a, b: a * np.exp(b*x[valid][0] + b*(t-x[valid][0])),
                           x[valid], y[valid], p0=(y[valid].min(), -1), maxfev=10000)
    # Refit in a numerically conventional a*exp(b*t) form.
    popt, pcov = curve_fit(lambda t, a, b: a*np.exp(b*t), x[valid], y[valid],
                           p0=(popt[0], popt[1]), maxfev=10000)
    predicted = popt[0] * np.exp(popt[1] * x[valid])
    residuals = y[valid] - predicted
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((y[valid]-np.mean(y[valid]))**2)
    r2 = 1-ss_res/ss_tot if ss_tot else 1.0
    return {"a": float(popt[0]), "b": float(popt[1]), "r_squared": float(r2),
            "rmse": float(np.sqrt(np.mean(residuals**2))),
            "predicted": predicted.tolist(), "residuals": residuals.tolist()}
