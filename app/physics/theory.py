"""Theory-lab numerical functions."""

import numpy as np
from app.constants import C, H, KB, ME


def varshni(temperature_k: float | list[float], eg0: float,
            alpha_ev_k: float, beta_k: float) -> float | list[float]:
    """Varshni relation Eg(T) = Eg0 - alpha*T^2/(T+beta)."""
    values = np.asarray(temperature_k, dtype=float)
    result = eg0 - alpha_ev_k * values**2 / (values + beta_k)
    return float(result) if result.ndim == 0 else result.tolist()


def planck_blackbody(wavelength_m: np.ndarray, temperature_k: float) -> np.ndarray:
    """Spectral energy density u(lambda,T)."""
    wl = np.asarray(wavelength_m, dtype=float)
    exponent = H*C/(wl*KB*temperature_k)
    return (8*np.pi*H*C/(wl**5))/(np.expm1(exponent))


def wien_peak_nm(temperature_k: float) -> float:
    # Wien displacement constant is 2.897771955e-3 m K.
    return 2.897771955e-3 / temperature_k * 1e9


def fermi_dirac(energy_ev: float | list[float], ef_ev: float, temperature_k: float):
    e = np.asarray(energy_ev, dtype=float)
    kt_ev = KB * temperature_k / 1.602176634e-19
    result = 1.0/(1.0+np.exp(np.clip((e-ef_ev)/kt_ev, -700, 700)))
    return float(result) if result.ndim == 0 else result.tolist()


def transient_temperature(t_s: float | list[float], tau_s: float,
                          initial_delta_k: float, final_delta_k: float,
                          heating: bool = True) -> float | list[float]:
    t = np.asarray(t_s, dtype=float)
    if heating:
        result = initial_delta_k + (final_delta_k-initial_delta_k)*(1-np.exp(-t/tau_s))
    else:
        result = initial_delta_k*np.exp(-t/tau_s)
    return float(result) if result.ndim == 0 else result.tolist()
