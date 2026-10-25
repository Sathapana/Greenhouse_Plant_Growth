"""Combined detector for the final comparison: Bonferroni max over components (``METHODOLOGY.md`` §2.1 interface).

Every component must score −log10 of a tail probability with ``threshold(α) = −log10 α`` (methods 05–08 do). The combined score
is the maximum component score; ``threshold(α) = −log10(α / k)`` for k components, so an alarm means some component alarms at
α / k and the joint false-alarm rate is at most α. ``explain`` returns the contributions of the component with the largest score
in that row. ``calibrate`` is forwarded to components that have it (validation tails).

Purpose: complementary detectors found in the branches — a state detector (static residual S, method 06), a change detector
(VARX innovation V, method 06) and an accumulating chart (MEWMA, method 07).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class Combined:
    def __init__(self, components: list):
        if len(components) < 2:
            raise ValueError("need at least two components")
        self.components = components

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "Combined":
        for c in self.components:
            c.fit(X, context)
            if not np.isclose(c.threshold(0.01), 2.0):
                raise ValueError(f"{type(c).__name__} does not score −log10 p (threshold(0.01) = {c.threshold(0.01)})")
        return self

    def calibrate(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "Combined":
        for c in self.components:
            if hasattr(c, "calibrate"):
                c.calibrate(X, context)
        return self

    def _scores(self, X: pd.DataFrame, context: pd.DataFrame | None) -> np.ndarray:
        return np.column_stack([c.score(X, context).to_numpy() for c in self.components])

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        S = self._scores(X, context)
        out = np.full(len(X), np.nan)
        ok = ~np.isnan(S).all(axis=1)
        out[ok] = np.nanmax(S[ok], axis=1)
        return pd.Series(out, index=X.index, name="score")

    def threshold(self, alpha: float) -> float:
        return float(-np.log10(alpha / len(self.components)))

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        S = self._scores(X, context)
        best = np.argmax(np.where(np.isnan(S), -np.inf, S), axis=1)
        parts = [c.explain(X, context).to_numpy() for c in self.components]
        out = np.full(parts[0].shape, np.nan)
        for i, P in enumerate(parts):
            m = best == i
            out[m] = P[m]
        out[np.isnan(S).all(axis=1)] = np.nan
        return pd.DataFrame(out, index=X.index, columns=list(X.columns))
