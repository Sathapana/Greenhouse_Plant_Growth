"""Train / validation / test splits (``METHODOLOGY.md`` §2.2; decisions D10, D12).

Primary: **blocked split**. Consecutive 7-day blocks, counted from the first timestamp, take the roles
train · train · train · val · test in a repeating pattern, so every season and strategy appears in each set.
Training days within ``buffer_days`` of a val/test block become ``buffer`` (dropped) — the anomaly
decorrelates within ≈ 4 h (EDA 04). On the 2019-12-15 → 2020-05-29 grid: ≈ 58 / 20 / 17 / 5 %
train / val / test / buffer.

Robustness run: ``chronological_split`` (first 60 % train, next 20 % val, last 20 % test).

All compartments share the same UTC grid, so a split depends on the index only. Days are counted from
``ORIGIN`` (first row of the UTC grid = local midnight CET), not from UTC midnight; the same origin
defines the weekly blocks of the bootstrap (``metrics``), so a subset of the grid stays aligned.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

TRAIN, VAL, TEST, BUFFER = "train", "val", "test", "buffer"
BLOCK_DAYS = 7
PATTERN: tuple[str, ...] = (TRAIN, TRAIN, TRAIN, VAL, TEST)
BUFFER_DAYS = 1
ORIGIN = pd.Timestamp("2019-12-15 23:00", tz="UTC")   # first row of clean.to_utc output
# D15: the final, partial validation block (2020-05-24 → 05-29) holds an end-of-season CO₂ wind-down that no training
# block contains (EDA 06). It stays in validation; calibration is also reported without it as a sensitivity check.
WIND_DOWN_BLOCK = 23


def day_number(index: pd.DatetimeIndex, origin: pd.Timestamp = ORIGIN) -> np.ndarray:
    """Whole days elapsed since ``origin``."""
    return np.asarray((index - origin) // pd.Timedelta("1D"), dtype=int)


def block_number(index: pd.DatetimeIndex, block_days: int = BLOCK_DAYS,
                 origin: pd.Timestamp = ORIGIN) -> np.ndarray:
    """Index of the ``block_days``-day block each timestamp falls in (the split and bootstrap blocks)."""
    return day_number(index, origin) // block_days


def wind_down_mask(index: pd.DatetimeIndex, origin: pd.Timestamp = ORIGIN) -> pd.Series:
    """True in the end-of-season wind-down block (D15) — for the with/without sensitivity check, not for the split."""
    return pd.Series(block_number(index, origin=origin) == WIND_DOWN_BLOCK, index=index, name="wind_down")


def _buffer(roles: np.ndarray, day: np.ndarray, buffer_days: int) -> np.ndarray:
    """Relabel training days within ``buffer_days`` of any held-out day as ``BUFFER``."""
    held = np.unique(day[roles != TRAIN])
    offsets = np.r_[-buffer_days:0, 1:buffer_days + 1]
    near = (held[:, None] + offsets).ravel()
    out = roles.copy()
    out[np.isin(day, near) & (roles == TRAIN)] = BUFFER
    return out


def blocked_split(index: pd.DatetimeIndex, block_days: int = BLOCK_DAYS, pattern: tuple[str, ...] = PATTERN,
                  buffer_days: int = BUFFER_DAYS, origin: pd.Timestamp = ORIGIN) -> pd.Series:
    """Role of every row (``train``/``val``/``test``/``buffer``) under the blocked split."""
    day = day_number(index, origin)
    roles = np.asarray(pattern, dtype=object)[(day // block_days) % len(pattern)]
    return pd.Series(_buffer(roles, day, buffer_days), index=index, name="split")


def chronological_split(index: pd.DatetimeIndex, fractions: tuple[float, float, float] = (0.6, 0.2, 0.2),
                        buffer_days: int = BUFFER_DAYS) -> pd.Series:
    """Robustness split: train on the first ``fractions[0]`` of rows, then val, then test; same buffer rule."""
    n = len(index)
    cut1 = int(fractions[0] * n)
    cut2 = cut1 + int(fractions[1] * n)
    roles = np.full(n, TEST, dtype=object)
    roles[:cut1], roles[cut1:cut2] = TRAIN, VAL
    start_held = index[cut1]
    roles[(roles == TRAIN) & (index >= start_held - pd.Timedelta(days=buffer_days))] = BUFFER
    return pd.Series(roles, index=index, name="split")
