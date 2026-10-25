"""Method 01 — univariate bands (``METHODOLOGY.md`` §4.1), the reference point for H1.

Each monitored variable gets its own band; an alarm is raised if **any** variable leaves its band. Bonferroni: each
variable is tested at α/p, so the joint false-alarm rate is at most α (p = number of variables).

All variants share one white-box score. For every variable j, the two-sided tail probability p_j of the observed value
under the fitted band model is computed; ``explain`` returns −log10 p_j ("surprise" in decades), ``score`` the maximum
over variables, and ``threshold(α) = −log10(α / p)`` — so ``score > threshold`` ⇔ some variable leaves its α/p band.

``kind="gaussian"``  p_j = 2·(1 − Φ(|x − μ_j| / σ_j))                        (mean ± z·σ bands)
``kind="quantile"``  p_j = 2·min(#train ≤ x + 1, #train ≥ x + 1) / (n + 1)     (empirical bands; floor 2/(n + 1))
``by_regime=True``   separate bands per D13 regime (``context["regime"]``); rows with a missing or rare regime use the
                     global bands.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

MIN_REGIME_ROWS = 500   # fewer training rows in a regime → fall back to the global bands


class UnivariateBands:
    def __init__(self, kind: str = "gaussian", by_regime: bool = False):
        if kind not in ("gaussian", "quantile"):
            raise ValueError(f"unknown kind {kind!r}")
        self.kind, self.by_regime = kind, by_regime

    def _fit_group(self, X: pd.DataFrame) -> dict:
        if self.kind == "gaussian":
            return {"mean": X.mean(), "sd": X.std()}
        return {"sorted": {c: np.sort(X[c].dropna().to_numpy()) for c in X.columns}}

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "UnivariateBands":
        self.columns = list(X.columns)
        self.groups = {None: self._fit_group(X)}
        if self.by_regime:
            reg = context["regime"].astype("string")
            for r in reg.dropna().unique():
                m = (reg == r).fillna(False).to_numpy()
                if m.sum() >= MIN_REGIME_ROWS:
                    self.groups[r] = self._fit_group(X[m])
        return self

    def _tail(self, X: pd.DataFrame, model: dict) -> pd.DataFrame:
        if self.kind == "gaussian":
            z = (X[self.columns] - model["mean"]) / model["sd"]
            return pd.DataFrame(2 * stats.norm.sf(z.abs()), index=X.index, columns=self.columns)
        out = {}
        for c in self.columns:
            ref, x = model["sorted"][c], X[c].to_numpy()
            n = len(ref)
            below = np.searchsorted(ref, x, side="right")          # #train ≤ x
            above = n - np.searchsorted(ref, x, side="left")       # #train ≥ x
            p = np.minimum(2 * (np.minimum(below, above) + 1) / (n + 1), 1.0)
            out[c] = np.where(np.isnan(x), np.nan, p)
        return pd.DataFrame(out, index=X.index)

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        p = self._tail(X, self.groups[None])
        if self.by_regime and context is not None:
            reg = context["regime"].astype("string").reindex(X.index)
            for r, model in self.groups.items():
                if r is None:
                    continue
                m = (reg == r).fillna(False).to_numpy()
                if m.any():
                    p.loc[m] = self._tail(X[m], model).to_numpy()
        return -np.log10(p)

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return self.explain(X, context).max(axis=1, skipna=True).rename("score")

    def threshold(self, alpha: float) -> float:
        return float(-np.log10(alpha / len(self.columns)))
