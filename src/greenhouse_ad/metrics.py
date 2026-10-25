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


# --- Detection metrics (injected test copies; METHODOLOGY.md §2.4) -------------------------------------------------
# An event counts as detected if an alarm occurs between its start and its end + DETECTION_TOLERANCE (smoothing
# detectors such as MEWMA react after a short fault has ended). Proposed with the injection parameters (D19).
DETECTION_TOLERANCE = pd.Timedelta("1h")
# Supplementary interior check (D22): an alarm in [start + INTERIOR_EDGE, end − INTERIOR_EDGE] — away from the edges of an
# injected event, where spliced (I2, I5) or stepped (I3, I4 end) injections create discontinuities that one-step change
# detectors react to (method 06, EXP-2026-10-25-013). Not a detection rule; reported next to recall.
INTERIOR_EDGE = pd.Timedelta("15min")


def alarm_runs(alarms: pd.Series) -> pd.DataFrame:
    """Consecutive alarm rows merged into runs: columns start, end, rows."""
    a = alarms.fillna(False).astype(bool)
    run = (a != a.shift()).cumsum()[a]
    if run.empty:
        return pd.DataFrame(columns=["start", "end", "rows"])
    return run.groupby(run).agg(start=lambda s: s.index[0], end=lambda s: s.index[-1], rows="size").reset_index(drop=True)


def false_alarms_per_day(alarms: pd.Series) -> float:
    """Alarm runs per day of evaluated time (grower-facing; one run = one notification)."""
    days = len(alarms) * (alarms.index[1] - alarms.index[0]) / pd.Timedelta("1D")
    return len(alarm_runs(alarms)) / days


def event_detection(alarms: pd.Series, truth: pd.DataFrame,
                    tolerance: pd.Timedelta = DETECTION_TOLERANCE) -> pd.DataFrame:
    """Per injected event (``truth`` from ``injection``): detected, first alarm time, delay from the event start."""
    t = alarms.index[alarms.fillna(False).astype(bool).to_numpy()]
    out = truth.copy()
    first = []
    for start, end in zip(truth["start"], truth["end"]):
        i = t.searchsorted(start)
        first.append(t[i] if i < len(t) and t[i] <= end + tolerance else pd.NaT)
    out["first_alarm"] = pd.Series(first, index=out.index, dtype=alarms.index.dtype)   # keeps tz when nothing is detected
    out["detected"] = out["first_alarm"].notna()
    out["delay"] = out["first_alarm"] - out["start"]
    return out


def interior_detection(alarms: pd.Series, truth: pd.DataFrame, edge: pd.Timedelta = INTERIOR_EDGE) -> pd.Series:
    """Per event: any alarm in [start + edge, end − edge] (D22). NaN (missing) for events too short to have an interior."""
    a = alarms.fillna(False).astype(bool)
    out = []
    for start, end in zip(truth["start"], truth["end"]):
        lo, hi = start + edge, end - edge
        out.append(bool(a[lo:hi].any()) if hi > lo else pd.NA)
    return pd.Series(out, index=truth.index, dtype="boolean", name="interior_detected")


def pr_auc(scores: pd.Series, labels: pd.Series) -> float:
    """Point-wise average precision (area under the precision–recall curve) on rows with a score."""
    from sklearn.metrics import average_precision_score
    m = scores.notna()
    return float(average_precision_score(labels[m].astype(bool), scores[m]))


def attribution(contributions: pd.DataFrame, detection: pd.DataFrame, k: int = 1) -> pd.DataFrame:
    """For detected single-variable events: is the injected variable among the top-``k`` contributions at the first
    alarm? ``contributions`` from ``Detector.explain``; ``detection`` from ``event_detection``."""
    out = detection[detection["detected"] & ~detection["variables"].str.contains(",")].copy()
    tops = []
    for ts in out["first_alarm"]:
        row = contributions.loc[ts]
        tops.append(",".join(row.nlargest(k).index))
    out["top_variables"] = tops
    out["correct"] = [v in top.split(",") for v, top in zip(out["variables"], out["top_variables"])]
    return out
