"""Psychrometric features (``METHODOLOGY.md`` §3.1) and humid-run windows for H4.

All are deterministic functions of air temperature T (°C) and relative humidity RH (%), using one consistent set of
Magnus–Tetens coefficients (a = 17.27, b = 237.3 °C), so ``saturation_vapour_pressure(dew_point(T, RH))`` equals the
actual vapour pressure exactly. Water vapour is treated as an ideal gas (R_v = 461.5 J/(kg·K)).

They carry no information beyond (Tair, Rhair) — they are for interpretation and for risk windows (H4), not extra
monitored variables.

Risk window (D16, EDA 07): RH > 90 % (sourced: Baptista et al. 2011, 2012; NC State Extension) sustained ≥ 4 h — the
duration is a labelled proxy (lower bound of the 4–6 h free-water infection period), always reported with the
``RISK_SENSITIVITY`` durations. Secondary window (D24): VPD < 0.20 kPa sustained ≥ 4 h (Prenger & Ling, OSU Extension
AEX-804-01: "disease infection is most damaging below 0.20 kPa"; an extension source that names no studies) — on these data a
stricter subset of the RH window (EXP-2026-10-26-002). Their 0.43 kPa limit is not used: it holds on 54–64 % of all rows.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

A, B = 17.27, 237.3   # Magnus–Tetens coefficients
R_V = 461.5           # J/(kg·K), specific gas constant of water vapour

RISK_RH = 90.0                                            # %, D16 (sourced)
RISK_MIN_DURATION = pd.Timedelta(hours=4)                 # D16 (proxy, see module docstring)
RISK_SENSITIVITY = tuple(pd.Timedelta(hours=h) for h in (1, 2, 6))
RISK_VPD = 0.20                                           # kPa, D24 (secondary window; Prenger & Ling AEX-804-01)


def saturation_vapour_pressure(t_air):
    """e_s(T) in kPa (Tetens)."""
    return 0.6108 * np.exp(A * t_air / (t_air + B))


def vapour_pressure_deficit(t_air, rh):
    """VPD = e_s(T) · (1 − RH/100), kPa."""
    return saturation_vapour_pressure(t_air) * (1 - rh / 100)


def absolute_humidity(t_air, rh):
    """Water-vapour density in g/m³."""
    return 1e6 * saturation_vapour_pressure(t_air) * (rh / 100) / (R_V * (t_air + 273.15))


def humidity_deficit(t_air, rh):
    """Absolute humidity deficit (g/m³): saturation vapour density × (1 − RH/100). Matches the logged ``HumDef``."""
    return 1e6 * saturation_vapour_pressure(t_air) / (R_V * (t_air + 273.15)) * (1 - rh / 100)


def dew_point(t_air, rh):
    """Dew point (°C), Magnus formula; RH ≤ 0 gives NaN."""
    rh = np.where(np.asarray(rh, dtype=float) > 0, rh, np.nan)
    g = np.log(rh / 100) + A * t_air / (B + t_air)
    out = B * g / (A - g)
    return pd.Series(out, index=t_air.index) if isinstance(t_air, pd.Series) else out


def humid_runs(condition: pd.Series, min_duration: pd.Timedelta) -> tuple[pd.Series, pd.DataFrame]:
    """Runs of consecutive True rows lasting at least ``min_duration``.

    ``condition``: boolean series on a regular time grid (missing counts as False, i.e. breaks a run).
    Returns (mask of rows inside a qualifying run, table of runs with start, end, duration).
    """
    cond = condition.fillna(False).astype(bool)
    step = cond.index[1] - cond.index[0]
    run_id = (cond != cond.shift()).cumsum()[cond]
    if run_id.empty:
        return pd.Series(False, index=cond.index, name="in_window"), pd.DataFrame(columns=["start", "end", "duration"])
    runs = run_id.groupby(run_id).agg(start=lambda s: s.index[0], end=lambda s: s.index[-1], rows="size")
    runs["duration"] = runs["rows"] * step
    keep = runs[runs["duration"] >= min_duration]
    mask = run_id.isin(keep.index).reindex(cond.index, fill_value=False).rename("in_window")
    return mask, keep[["start", "end", "duration"]].reset_index(drop=True)


def risk_windows(rh: pd.Series, min_duration: pd.Timedelta = RISK_MIN_DURATION) -> tuple[pd.Series, pd.DataFrame]:
    """D16 risk windows: runs of ``rh > RISK_RH`` lasting ≥ ``min_duration``. Pass RH with flagged rows set to NaN."""
    return humid_runs((rh > RISK_RH).astype("boolean").mask(rh.isna()), min_duration)


def vpd_risk_windows(t_air: pd.Series, rh: pd.Series,
                     min_duration: pd.Timedelta = RISK_MIN_DURATION) -> tuple[pd.Series, pd.DataFrame]:
    """D24 secondary risk windows: runs of VPD < ``RISK_VPD`` lasting ≥ ``min_duration``. Pass Tair and RH with flagged rows
    set to NaN (a missing value breaks a run)."""
    v = vapour_pressure_deficit(t_air, rh)
    return humid_runs((v < RISK_VPD).astype("boolean").mask(v.isna()), min_duration)
