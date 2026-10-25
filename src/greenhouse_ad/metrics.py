"""Evaluation metrics (``METHODOLOGY.md`` §2.4).

Uncertainty (D12): alarms come in runs, so rows are not independent (EDA 04: n_eff ≈ 1–10 % of rows).
Every rate is reported with a 95 % **block-bootstrap** interval: whole groups (days, or the 7-day split
blocks) are resampled with replacement and the rate is recomputed as Σ hits / Σ rows over the resample.
i.i.d. binomial intervals are not used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from greenhouse_ad.splits import BLOCK_DAYS, ORIGIN, day_number

N_BOOT = 2000
SEED = 0


def block_bootstrap_ci(hits, groups, n_boot: int = N_BOOT, level: float = 0.95,
                       seed: int = SEED) -> tuple[float, float]:
    """Percentile interval of the rate ``mean(hits)`` when whole ``groups`` are resampled."""
    hits = np.asarray(hits, dtype=float)
    agg = pd.DataFrame({"h": hits, "g": np.asarray(groups)}).groupby("g")["h"].agg(["sum", "count"])
    s, c = agg["sum"].to_numpy(), agg["count"].to_numpy()
    k = np.random.default_rng(seed).integers(0, len(s), size=(n_boot, len(s)))
    rates = s[k].sum(axis=1) / c[k].sum(axis=1)
    lo, hi = np.percentile(rates, [50 * (1 - level), 50 * (1 + level)])
    return float(lo), float(hi)


def rate_with_ci(hits: pd.Series, origin: pd.Timestamp = ORIGIN, n_boot: int = N_BOOT,
                 level: float = 0.95, seed: int = SEED) -> dict[str, float]:
    """Rate of a boolean series (time-indexed, already restricted to the rows evaluated) with day- and
    week-block bootstrap intervals. Weeks are the 7-day split blocks when ``origin`` is the split origin."""
    day = day_number(hits.index, origin)
    day_ci = block_bootstrap_ci(hits, day, n_boot, level, seed)
    week_ci = block_bootstrap_ci(hits, day // BLOCK_DAYS, n_boot, level, seed)
    return {"rate": float(np.mean(hits)), "n": len(hits),
            "day_lo": day_ci[0], "day_hi": day_ci[1], "week_lo": week_ci[0], "week_hi": week_ci[1]}
