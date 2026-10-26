"""Walk-forward evaluation — weekly refit on past data only (robustness run D28, ``METHODOLOGY.md`` §2.2).

The blocked split (D10) fits on weeks that lie after the test weeks (interpolation within the season); the chronological run
never refits (extrapolation). ``WalkForward`` measures the deployment case in between: at the start of every 7-day block
(``splits.block_number``) from ``first_block`` on, a fresh detector is fitted on the rows of the trailing ``window_weeks``
weeks (``None`` = all past rows) and scores that block only.

``WalkForward`` implements the ``Detector`` protocol, so ``evaluate(..., fitted=wf)`` runs the frozen harness unchanged — same
test weeks, injected copies, seeds and interior check as ``protocol-v1``, i.e. paired with the blocked results:

- ``fit(X, context)`` receives **every** row a detector may be fitted on (the D18 fit mask over the whole season); each week's
  model only sees the rows before the week starts.
- ``score`` = the week model's score / its own ``threshold(alpha)``, so the alarm rule is ``score > 1`` for every week;
  ``threshold`` exists for that one ``alpha`` only. Each week is scored from ``warm_up`` before its start (lags, chart memory).
  Rows before ``first_block`` get no score (NaN → no alarm).
- Context set-points that are quasi-constant in a window (one value on ≥ ``QUASI_CONSTANT`` of its rows) are dropped from that
  week's model: a constant column is collinear with the intercept, the least-squares split between them is arbitrary, and a
  step in that set-point the next week would create a spurious prediction jump (an artefact of short windows).

``make(setpoints)`` builds one week's detector from the set-point columns kept for that week; detectors without set-points
ignore the argument.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from greenhouse_ad.features import SETPOINT_COLS
from greenhouse_ad.splits import BLOCK_DAYS, ORIGIN, block_number

FIRST_BLOCK = 4                         # 2020-01-12 23:00 UTC: first block with ≥ 13 days of history after the start-up (D18)
WARM_UP = pd.Timedelta("1D")
QUASI_CONSTANT = 0.99
WEEK = pd.Timedelta(days=BLOCK_DAYS)


def block_start(b: int) -> pd.Timestamp:
    return ORIGIN + b * WEEK


def quasi_constant(context: pd.DataFrame, columns, share: float = QUASI_CONSTANT) -> tuple[str, ...]:
    """Columns whose most frequent value covers ≥ ``share`` of the non-missing rows (or that are entirely missing)."""
    out = []
    for c in columns:
        v = context[c].dropna()
        if v.empty or v.value_counts(normalize=True).iloc[0] >= share:
            out.append(c)
    return tuple(out)


class WalkForward:
    def __init__(self, make: Callable[[tuple[str, ...]], object], window_weeks: int | None = 4, alpha: float = 0.01,
                 setpoints: tuple[str, ...] = SETPOINT_COLS, first_block: int = FIRST_BLOCK, warm_up: pd.Timedelta = WARM_UP):
        self.make, self.window_weeks, self.alpha = make, window_weeks, alpha
        self.setpoints, self.first_block, self.warm_up = tuple(setpoints), first_block, warm_up

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "WalkForward":
        self.columns = list(X.columns)
        self.models, self.thresholds, self.info = {}, {}, []
        last = int(block_number(X.index).max())
        for b in range(self.first_block, last + 1):
            start = block_start(b)
            hist = X.index < start
            if self.window_weeks is not None:
                hist &= X.index >= start - self.window_weeks * WEEK
            if not hist.any():
                continue
            C = context.loc[hist] if context is not None else None
            dropped = quasi_constant(C, self.setpoints) if C is not None and self.setpoints else ()
            det = self.make(tuple(c for c in self.setpoints if c not in dropped)).fit(X.loc[hist], C)
            thr = det.threshold(self.alpha)
            if not thr > 0:
                raise ValueError(f"block {b}: threshold {thr} must be positive for the ratio score")
            self.models[b], self.thresholds[b] = det, thr
            self.info.append({"block": b, "start": start, "fit_rows": int(hist.sum()),
                              "fit_from": X.index[hist].min(), "fit_to": X.index[hist].max(), "dropped_setpoints": dropped})
        self.info = pd.DataFrame(self.info)
        return self

    def _per_block(self, X: pd.DataFrame, context: pd.DataFrame | None, fn) -> pd.DataFrame:
        out = []
        for b, det in self.models.items():
            start = block_start(b)
            seg = (X.index >= start - self.warm_up) & (X.index < start + WEEK)
            if not seg.any():
                continue
            C = context.loc[seg] if context is not None else None
            r = fn(b, det, X.loc[seg], C)
            out.append(r[r.index >= start])
        return pd.concat(out) if out else None

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        s = self._per_block(X, context, lambda b, det, Xs, Cs: det.score(Xs, Cs) / self.thresholds[b])
        out = pd.Series(np.nan, index=X.index, name="score")
        if s is not None:
            out.loc[s.index] = s.to_numpy()
        return out

    def threshold(self, alpha: float) -> float:
        if not np.isclose(alpha, self.alpha):
            raise ValueError(f"WalkForward is calibrated for alpha = {self.alpha} only")
        return 1.0

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        e = self._per_block(X, context, lambda b, det, Xs, Cs: det.explain(Xs, Cs))
        out = pd.DataFrame(np.nan, index=X.index, columns=self.columns)
        if e is not None:
            out.loc[e.index, self.columns] = e[self.columns].to_numpy()
        return out


def raw_statistic(det, X: pd.DataFrame, context: pd.DataFrame | None) -> pd.Series:
    """The detector's unsaturated statistic (D², chart T², …) when it has one, else its score (continuous for G and M)."""
    return det.statistic(X, context) if hasattr(det, "statistic") else det.score(X, context)


class OutOfSampleThreshold:
    """Out-of-sample thresholds for a fitted ``WalkForward`` (D31, H8).

    Each week b is scored on the week model's raw statistic divided by τ_b, the (1 − α) quantile of the out-of-sample statistics
    of the clean rows of the trailing ``weeks`` previous weeks (``None`` = all previous weeks), each scored by its own past-only
    week model. Weeks with fewer than ``min_weeks`` previous weeks of statistics get no threshold and no score. The training-tail
    p-value of the week models is not used: it saturates where next week's tail lies beyond the training range (D29 diagnostic).
    ``threshold(alpha)`` = 1; ``explain`` = the week models' contributions (unchanged by the threshold).
    """

    def __init__(self, wf: WalkForward, weeks: int | None = 4, min_weeks: int = 2, alpha: float | None = None):
        self.wf, self.weeks, self.min_weeks = wf, weeks, min_weeks
        self.alpha = wf.alpha if alpha is None else alpha
        self.columns = wf.columns

    def statistic(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        s = self.wf._per_block(X, context, lambda b, det, Xs, Cs: raw_statistic(det, Xs, Cs))
        out = pd.Series(np.nan, index=X.index, name="statistic")
        if s is not None:
            out.loc[s.index] = s.to_numpy()
        return out

    def calibrate_out_of_sample(self, X: pd.DataFrame, context: pd.DataFrame | None, clean: pd.Series,
                                statistic: pd.Series | None = None) -> "OutOfSampleThreshold":
        """Set τ_b from the out-of-sample statistics of the ``clean`` rows (past weeks only); ``statistic`` reuses a
        precomputed ``self.statistic(X, context)``."""
        s = self.statistic(X, context) if statistic is None else statistic
        s = s[clean.reindex(s.index, fill_value=False).to_numpy() & s.notna().to_numpy()]
        blk, vals = block_number(s.index), s.to_numpy()
        self.thresholds, info = {}, []
        for b in self.wf.models:
            lo = -np.inf if self.weeks is None else b - self.weeks
            m = (blk >= lo) & (blk < b)
            n_weeks = len(np.unique(blk[m]))
            if n_weeks < self.min_weeks:
                continue
            tau = float(np.quantile(vals[m], 1 - self.alpha))
            if not tau > 0:
                raise ValueError(f"block {b}: out-of-sample threshold {tau} must be positive")
            self.thresholds[b] = tau
            info.append({"block": b, "weeks_used": n_weeks, "rows_used": int(m.sum()), "tau": tau})
        self.info = pd.DataFrame(info)
        return self

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        s = self.statistic(X, context)
        tau = pd.Series(block_number(X.index), index=X.index).map(self.thresholds)
        return (s / tau).rename("score")

    def threshold(self, alpha: float) -> float:
        if not np.isclose(alpha, self.alpha):
            raise ValueError(f"OutOfSampleThreshold is calibrated for alpha = {self.alpha} only")
        return 1.0

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        e = self.wf.explain(X, context)
        has = pd.Series(block_number(X.index), index=X.index).isin(list(self.thresholds)).to_numpy()
        return e.where(pd.DataFrame(np.repeat(has[:, None], e.shape[1], axis=1), index=e.index, columns=e.columns))
