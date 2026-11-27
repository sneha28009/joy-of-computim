"""Thermal resistance, junction temperature and cooling calculations."""

import numpy as np
from scipy.optimize import curve_fit
from app.physics.regression import linear_fit


def vf_calibration(temperature_c: list[float], vf_v: list[float]) -> dict:
    return linear_fit(temperature_c, vf_v)


def junction_temperature(tref_c: float, vf_v: float, vf_ref_v: float,
                        kt_v_per_c: float) -> float:
    if kt_v_per_c == 0:
        raise ValueError("Calibrated kT cannot be zero")
    return tref_c + (vf_v-vf_ref_v)/kt_v_per_c


def thermal_resistance(power_w: list[float], temp_c: list[float],
                       ta_c: float) -> dict:
    fit = linear_fit(power_w, [tc-ta_c for tc in temp_c])
    rtheta = fit["slope"]
    return {**fit, "rtheta_c_per_w": rtheta, "mean_delta_c":
            float(np.mean([tc-ta_c for tc in temp_c]))}


def power_heat(voltage_v: float, current_a: float,
               optical_power_w: float = 0.0) -> float:
    power = voltage_v*current_a-optical_power_w
    if power < 0:
        raise ValueError("Pheat cannot be negative")
    return float(power)


def cooling_fit(time_s: list[float], temperature_c: list[float],
                ambient_c: float) -> dict:
    t = np.asarray(time_s, float)
    dt = np.asarray(temperature_c, float)-ambient_c
    valid = np.isfinite(t) & np.isfinite(dt) & (dt > 0)
    def model(x, offset, delta, tau):
        return offset+delta*np.exp(-x/tau)
    popt, pcov = curve_fit(model, t[valid], np.asarray(temperature_c)[valid],
                           p0=(ambient_c, max(dt[valid])-ambient_c, 30),
                           maxfev=10000)
    predicted = model(t[valid], *popt)
    residual = np.asarray(temperature_c)[valid]-predicted
    ss_res = np.sum(residual**2)
    ss_tot = np.sum((np.asarray(temperature_c)[valid]-np.mean(np.asarray(temperature_c)[valid]))**2)
    r2 = 1-ss_res/ss_tot if ss_tot else 1.0
    return {"offset_c": float(popt[0]), "delta_c": float(popt[1]),
            "tau_s": float(popt[2]), "r_squared": float(r2),
            "predicted": predicted.tolist(), "residuals": residual.tolist()}
