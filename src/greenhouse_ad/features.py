"""Monitored feature matrix X and context C (``METHODOLOGY.md`` §2.1).

X = {Tair, logit(Rhair/100), CO2air} (decisions D6, D11). Relative humidity is bounded at 100 %
and strongly left-skewed; the logit makes it near-symmetric (EDA 03).

Fitting uses only rows that are unflagged and non-missing in *all* monitored variables and lie after the start-up
weeks (``fit_mask``; D18); the other rows stay in the data and in the evaluation sets (D7, D9).

C (``context``) = regime (D13: sun × lamps), controller clock, actuators (incl. heating-pipe temperatures,
D6), computed light, climate set-points and outdoor weather. ``HumDef`` is a cross-check (QC), not context.
``clock_hour`` is the climate computer's clock: Reference's lamp schedule (on 00:05, off 18:05) is fixed on it across
the CET → CEST switch, whereas several AI teams keep fixed UTC times (AICU, TheAutomators, Digilog) — use the UTC
index for those.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from greenhouse_ad.clean import X_VARS, controller_time

X_COLS: tuple[str, ...] = ("Tair", "logit_rh", "CO2air")
LOGIT_EPS = 1e-4   # clip RH/100 to [eps, 1 − eps]: RH = 100 % (saturated, valid) stays finite

START_UP_END = pd.Timestamp("2019-12-30 23:00", tz="UTC")   # D18: 16–30 Dec (local) not used for fitting (EDA 08)
SUN_IGLOB = 10.0   # W/m²; "sun" = outdoor global radiation above this (EDA 03, D13)
REGIMES: tuple[str, ...] = ("night", "night+lamps", "day", "day+lamps")
ACTUATOR_COLS: tuple[str, ...] = ("AssimLight", "VentLee", "Ventwind", "EnScr", "BlackScr", "co2_dos",
                                  "PipeLow", "PipeGrow")       # pipes: 0 = circuit off
# Tot_PAR includes the lamp PAR, so the led_nan_artifact flag (qc_Tot_PAR_Lamps) applies to both (EDA 05 follow-up)
LIGHT_COLS: tuple[str, ...] = ("Tot_PAR", "Tot_PAR_Lamps", "qc_Tot_PAR_Lamps")
SETPOINT_COLS: tuple[str, ...] = ("t_heat_vip", "t_ventlee_vip", "t_ventwind_vip", "t_rail_min_vip", "t_grow_min_vip",
                                  "co2_vip", "dx_vip", "assim_vip", "scr_enrg_vip", "scr_blck_vip", "window_pos_lee_vip")
# D25 (EXP-2026-10-26-003): set-points the controller computes from the measured climate in that compartment (feedback) —
# not used as context there; every other realised set-point is a schedule (exogenous)
FEEDBACK_SETPOINTS: dict[str, tuple[str, ...]] = {"Automatoes": ("window_pos_lee_vip",), "Digilog": ("co2_vip",)}
WEATHER_COLS: tuple[str, ...] = ("Tout", "Rhout", "AbsHumOut", "Iglob", "PARout", "Pyrgeo", "RadSum", "Windsp",
                                 "Winddir", "Rain")


def logit_rh(rh):
    """``log(p / (1 − p))`` with ``p = rh / 100`` clipped to ``[LOGIT_EPS, 1 − LOGIT_EPS]``; NaN stays NaN."""
    p = np.clip(np.asarray(rh, dtype=float) / 100, LOGIT_EPS, 1 - LOGIT_EPS)
    out = np.log(p / (1 - p))
    return pd.Series(out, index=rh.index, name="logit_rh") if isinstance(rh, pd.Series) else out


def monitored(df: pd.DataFrame) -> pd.DataFrame:
    """X with columns ``X_COLS``, same index as ``df`` (a cleaned climate frame)."""
    return pd.DataFrame({"Tair": df["Tair"], "logit_rh": logit_rh(df["Rhair"]), "CO2air": df["CO2air"]},
                        index=df.index)


def fit_mask(df: pd.DataFrame, exclude_start_up: bool = True) -> pd.Series:
    """True on rows a detector may be fitted on: every monitored variable present and unflagged, and (D18) not in the
    start-up weeks. ``exclude_start_up=False`` reproduces the pre-D18 mask (EDA 05–08 notebooks)."""
    flagged = df[[f"qc_{v}" for v in X_VARS]].any(axis=1)
    ok = ~flagged & df[list(X_VARS)].notna().all(axis=1)
    if exclude_start_up:
        ok &= df.index >= START_UP_END
    return ok.rename("fit_ok")


def _above(x: pd.Series, threshold: float) -> pd.Series:
    """``x > threshold`` as nullable boolean; missing ``x`` stays missing."""
    return (x > threshold).astype("boolean").mask(x.isna())


def regime(sun: pd.Series, lamps: pd.Series) -> pd.Series:
    """D13 regime label (categorical ``REGIMES``); missing where sun or lamps is missing."""
    code = sun.astype("Int8") * 2 + lamps.astype("Int8")             # night 0, night+lamps 1, day 2, day+lamps 3
    labels = pd.Categorical.from_codes(code.fillna(-1).astype(int), categories=list(REGIMES))
    return pd.Series(labels, index=sun.index, name="regime")


def exogenous_setpoints(compartment: str) -> tuple[str, ...]:
    """``SETPOINT_COLS`` without the compartment's feedback set-points (D25) — the ``setpoints=`` of the ``-exo`` detectors."""
    return tuple(c for c in SETPOINT_COLS if c not in FEEDBACK_SETPOINTS.get(compartment, ()))


def diurnal(index: pd.DatetimeIndex, harmonics: int = 2) -> pd.DataFrame:
    """sin/cos of the UTC hour of day, harmonics 1 … ``harmonics`` (D21; columns ``sin1, cos1, sin2, cos2``). UTC because the
    diurnal structure follows the sun (structure check EXP-2026-10-25-011); use ``context["clock_hour"]`` for controller
    schedules."""
    w = 2 * np.pi * (index.hour + index.minute / 60) / 24
    cols = {}
    for k in range(1, harmonics + 1):
        cols[f"sin{k}"], cols[f"cos{k}"] = np.sin(k * w), np.cos(k * w)
    return pd.DataFrame(cols, index=index)


def context(df: pd.DataFrame, wx: pd.DataFrame) -> pd.DataFrame:
    """Context C for one compartment: ``df`` from ``clean.clean_climate``, ``wx`` from ``clean.clean_weather``."""
    wx = wx.reindex(df.index)
    sun, lamps = _above(wx["Iglob"], SUN_IGLOB).rename("sun"), _above(df["AssimLight"], 0).rename("lamps")
    clock = controller_time(df.index)
    clock_hour = pd.Series(clock.hour + clock.minute / 60, index=df.index, name="clock_hour")
    return pd.concat([sun, lamps, regime(sun, lamps), clock_hour, df[list(ACTUATOR_COLS + LIGHT_COLS + SETPOINT_COLS)],
                      wx[list(WEATHER_COLS)]], axis=1)
