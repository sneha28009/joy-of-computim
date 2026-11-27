"""Unit conversion helpers."""

from app.constants import C, E, H


def wavelength_nm_to_ev(wavelength_nm: float) -> float:
    if wavelength_nm <= 0:
        raise ValueError("Wavelength must be positive")
    return 1240.0 / wavelength_nm


def ev_to_joules(ev: float) -> float:
    return ev * E


def joules_to_ev(joules: float) -> float:
    return joules / E


def nm_to_m(wavelength_nm: float) -> float:
    return wavelength_nm * 1e-9


def ma_to_a(current_ma: float) -> float:
    return current_ma * 1e-3


def celsius_to_kelvin(temperature_c: float) -> float:
    return temperature_c + 273.15


def kelvin_to_celsius(temperature_k: float) -> float:
    return temperature_k - 273.15


def plancks_constant_from_slope(slope_v_m: float) -> float:
    """Planck constant from slope Vknee versus 1/lambda in V m."""
    return slope_v_m * E / C
