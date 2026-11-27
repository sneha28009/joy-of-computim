"""Copper resistance and NTC thermistor calculations."""

import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import linregress
from app.constants import KB, ME
from app.physics.conversions import celsius_to_kelvin


def copper_fit(temperature_c: list[float], voltage_v: list[float],
               current_a: list[float], coefficient: float = 5.12e-13,
               ef_enabled: bool = False) -> dict:
    tc = np.asarray(temperature_c, float)
    v = np.asarray(voltage_v, float)
    i = np.asarray(current_a, float)
    valid = np.isfinite(tc) & np.isfinite(v) & np.isfinite(i) & (i != 0)
    resistance = v[valid]/i[valid]
    temperature_k = celsius_to_kelvin(tc[valid])
    fit = linregress(tc[valid], resistance)
    predicted = fit.intercept + fit.slope*tc[valid]
    ef = coefficient*(fit.slope**2) if ef_enabled else None
    vf = float(np.sqrt(2*ef/ME)) if ef is not None and ef > 0 else None
    return {
        "slope": float(fit.slope), "intercept": float(fit.intercept),
        "r_squared": float(fit.rvalue**2), "residuals": (resistance-predicted).tolist(),
        "resistance": resistance.tolist(), "temperature_k": temperature_k.tolist(),
        "fermi_energy_ev": None if ef is None else float(ef),
        "fermi_velocity_m_s": vf,
        "ef_enabled": ef_enabled,
        "n_valid": int(valid.sum()), "n_flagged": int((~valid).sum()),
    }


def ntc_fit(temperature_c: list[float], resistance_ohm: list[float]) -> dict:
    tc = np.asarray(temperature_c, float)
    r = np.asarray(resistance_ohm, float)
    valid = np.isfinite(tc) & np.isfinite(r) & (r > 0) & ((tc+273.15) > 0)
    t = tc[valid]+273.15
    rr = r[valid]
    invt = 1/t
    linear = linregress(invt, np.log(rr))
    beta_linear = float(linear.slope)
    t0 = np.mean(t)
    beta = max(beta_linear, 0.0)
    r0 = float(np.exp(np.mean(np.log(rr) - beta*(1/t-1/t0))))
    def model(temp, beta_value, r0_value):
        return r0_value*np.exp(beta_value*(1/temp-1/t0))
    popt, _ = curve_fit(model, t, rr, p0=(beta, r0),
                        bounds=((0.0, 0.0), (np.inf, np.inf)), maxfev=10000)
    beta, r0 = float(popt[0]), float(popt[1])
    nonlinear_predicted = model(t, beta, r0)
    ss_res = np.sum((rr-nonlinear_predicted)**2)
    ss_tot = np.sum((rr-np.mean(rr))**2)
    r2 = 1-ss_res/ss_tot if ss_tot else 1.0
    alpha = -beta/(t*t)
    return {
        "beta": beta, "r0": r0, "r_squared_nonlinear": float(r2),
        "beta_linear": beta_linear, "linear_r_squared": float(linear.rvalue**2),
        "temperature_k": t.tolist(), "resistance": rr.tolist(),
        "predicted": nonlinear_predicted.tolist(),
        "residuals": (rr-nonlinear_predicted).tolist(),
        "alpha_per_k": alpha.tolist(),
        "n_valid": int(valid.sum()), "n_flagged": int((~valid).sum()),
    }
