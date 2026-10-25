"""Cleaning rules from EDA step 2 (``notebooks/00_eda/02_data_quality.ipynb``).

Principle (decision D7): **flag, don't delete**. Values are never changed or dropped;
each monitored variable gets a reason per row (``qc_reasons``) and a boolean
``qc_<var>`` column (``add_qc_flags``). Detectors are fitted on unflagged rows only;
flagged rows stay in the evaluation sets.

Time correction
---------------
The raw grid is regular, but the logger clock is CET (UTC+1) up to the outage of
2020-03-30 06:30–07:45 and CEST (UTC+2) after it (solar-timing fit, EDA 02). The
missing hour is hidden inside that 16-row outage. ``to_utc`` maps both parts to UTC
and reindexes on a regular 5-min UTC grid; the outage then spans 4 real steps.

Reasons, in order of precedence
-------------------------------
``missing``          NaN in the raw file (outages, see DATA_DICTIONARY §6)
``out_of_range``     physically impossible: Rhair ∉ (0, 100], CO2air ≤ 0 (−499 = error code), Tair ∉ [0, 50]
``glitch``           spike-and-return: |x − centred 7-step median| > limit (Tair 5 °C, Rhair 25 %)
``humdef_mismatch``  Tair and Rhair: the process computer's ``HumDef`` differs from ``humidity_deficit(Tair, Rhair)``
                     by > 0.5 g/m³ — normally they agree to rounding (≤ 0.07 g/m³), so the logged Tair/Rhair are not
                     the values the climate computer saw (EDA 05, Reference 2019-12-16 and 2020-01-08)
``ceiling``          CO2air at the sensor maximum (2000 ppm) — censored, true value unknown
``co2_spike``        one-sample CO2 excursion > 500 ppm from the centred median — suspect, not proven
``halo``             within ±2 steps of an out_of_range / glitch / humdef_mismatch row in *any* monitored variable
                     (faults hit the measuring box, so neighbours and other variables are unreliable)
``led_nan_artifact`` Tot_PAR_Lamps = 0 while lamps are on and all LED intensities are NaN
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from greenhouse_ad.io import RAW_DIR, load_climate, load_weather

X_VARS: tuple[str, ...] = ("Tair", "Rhair", "CO2air")
LED_COLS: tuple[str, ...] = ("int_blue_vip", "int_red_vip", "int_farred_vip", "int_white_vip")

# Logging outage that hides the CET -> CEST clock change (local labels, inclusive).
DST_GAP = (pd.Timestamp("2020-03-30 06:30"), pd.Timestamp("2020-03-30 07:45"))

RANGES = {"Tair": (0.0, 50.0), "Rhair": (0.0, 100.0)}   # Rhair lower bound is exclusive
CO2_CEILING = 2000.0
GLITCH_LIMITS = {"Tair": 5.0, "Rhair": 25.0}   # ≈ p99.99 of pooled |5-min steps| (5.1 °C, 18.6 %)
CO2_SPIKE_LIMIT = 500.0
GLITCH_WINDOW = 7
HALO_STEPS = 2
HUMDEF_LIMIT = 0.5   # g/m³; ≈ 7× the largest rounding residual in the AI compartments (EDA 05)


def humidity_deficit(t_air, rh):
    """Absolute humidity deficit (g/m³): saturation vapour density (Tetens, ideal gas) × (1 − RH/100)."""
    es = 0.6108 * np.exp(17.27 * t_air / (t_air + 237.3))          # kPa
    return 1e6 * es / (461.5 * (t_air + 273.15)) * (1 - rh / 100)


def to_utc(df: pd.DataFrame, freq: str = "5min") -> pd.DataFrame:
    """Map naive local labels to UTC (CET before ``DST_GAP``, CEST after) on a regular grid."""
    idx = df.index
    before, after = idx < DST_GAP[0], idx > DST_GAP[1]
    out = pd.concat([
        df[before].set_axis(idx[before] - pd.Timedelta(hours=1)),
        df[after].set_axis(idx[after] - pd.Timedelta(hours=2)),
    ])
    out.index = out.index.tz_localize("UTC")
    grid = pd.date_range(out.index[0], out.index[-1], freq=freq, name="time_utc")
    return out.reindex(grid)


def controller_time(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Inverse of ``to_utc``: naive labels on the climate computer's clock (CET, CEST from the 2020-03-30 outage).

    Control schedules (e.g. Reference's 18:05 temperature drop) follow this clock, not UTC or legal time.
    """
    switch = (DST_GAP[1] - pd.Timedelta(hours=2)).tz_localize("UTC")      # first CEST row, 05:45 UTC
    offset = np.where(index < switch, 1, 2) * pd.Timedelta(hours=1)
    return (index + offset).tz_localize(None)


def _deviation(x: pd.Series) -> pd.Series:
    med = x.rolling(GLITCH_WINDOW, center=True, min_periods=GLITCH_WINDOW // 2 + 1).median()
    return (x - med).abs()


def qc_reasons(df: pd.DataFrame) -> pd.DataFrame:
    """One column per monitored variable (+ ``Tot_PAR_Lamps``): reason string, or NA if clean."""
    hard = {}
    rules = {}
    mismatch = (df["HumDef"] - humidity_deficit(df["Tair"], df["Rhair"])).abs() > HUMDEF_LIMIT
    for v in X_VARS:
        x = df[v]
        if v == "CO2air":
            oor = x <= 0
            glitch = pd.Series(False, index=df.index)
            ceiling = x >= CO2_CEILING
            spike = _deviation(x) > CO2_SPIKE_LIMIT
        else:
            lo, hi = RANGES[v]
            oor = (x <= lo) | (x > hi) if v == "Rhair" else (x < lo) | (x > hi)
            glitch = _deviation(x) > GLITCH_LIMITS[v]
            ceiling = spike = pd.Series(False, index=df.index)
        inconsistent = mismatch if v != "CO2air" else pd.Series(False, index=df.index)
        hard[v] = oor | glitch | inconsistent
        rules[v] = [("missing", x.isna()), ("out_of_range", oor), ("glitch", glitch),
                    ("humdef_mismatch", inconsistent), ("ceiling", ceiling), ("co2_spike", spike)]

    any_hard = pd.concat(hard, axis=1).any(axis=1)
    halo = any_hard.astype(int).rolling(2 * HALO_STEPS + 1, center=True, min_periods=1).max().astype(bool)

    out = pd.DataFrame(index=df.index)
    for v in X_VARS:
        labels, conds = zip(*rules[v], ("halo", halo))
        conds = [np.asarray(c, dtype=bool) for c in conds]
        out[v] = pd.Series(np.select(conds, labels, default=""), index=df.index).replace("", pd.NA)

    leds_nan = df[list(LED_COLS)].isna().all(axis=1)
    artifact = (df["AssimLight"] > 0) & (df["Tot_PAR_Lamps"] < 1) & leds_nan
    out["Tot_PAR_Lamps"] = pd.Series(np.where(artifact, "led_nan_artifact", pd.NA), index=df.index)
    return out.astype("string")


def add_qc_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``df`` with boolean ``qc_<var>`` columns (True = do not fit on this value)."""
    flags = qc_reasons(df).notna().add_prefix("qc_")
    return pd.concat([df, flags], axis=1)


def clean_climate(compartment: str, raw_dir: str | Path = RAW_DIR) -> pd.DataFrame:
    """Load one compartment, fill LED intensities when lamps are off, convert to UTC, add QC flags."""
    df = load_climate(compartment, raw_dir)
    lamps_off = df["AssimLight"] == 0
    for c in LED_COLS:
        df.loc[lamps_off & df[c].isna(), c] = 0.0
    return add_qc_flags(to_utc(df))


def clean_weather(raw_dir: str | Path = RAW_DIR) -> pd.DataFrame:
    """Load the outdoor weather, round the binary rain flag, convert to UTC."""
    wx = load_weather(raw_dir)
    wx["Rain"] = wx["Rain"].round()
    return to_utc(wx)
