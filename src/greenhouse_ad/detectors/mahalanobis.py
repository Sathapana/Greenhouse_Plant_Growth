"""Method 02 — global Mahalanobis distance (``METHODOLOGY.md`` §4.2), the multivariate contrast for H1.

    D²(x) = (x − μ̂)ᵀ Σ̂⁻¹ (x − μ̂)            μ̂, Σ̂ = sample mean and covariance (ddof = 1) of the training rows

``score`` = D². Thresholds:

``threshold="F"``          finite-sample prediction distribution of a new point (μ̂, Σ̂ from n Gaussian points):
                           D² ~ p(n+1)(n−1) / (n(n−p)) · F(p, n−p)   (≈ χ²ₚ for large n)
``threshold="validation"`` empirical (1 − α) quantile of D² on the clean validation rows (``calibrate`` hook of
                           ``greenhouse_ad.evaluate``)

``explain`` — per-variable decomposition of D², three choices:

``contribution="rbc"``       reconstruction-based contribution (Alcalá & Qin 2009): the drop in D² when variable j is
                             replaced by its best reconstruction from the others,
                             RBC_j = (Σ̂⁻¹d)_j² / (Σ̂⁻¹)_jj,   d = x − μ̂.
                             Non-negative; RBC_j ~ χ²₁ under the model; does not sum to D².
``contribution="whitened"``  z = Σ̂^{-1/2} d with the symmetric root (ZCA, the whitening closest to the original axes);
                             contribution z_j², sums to D².
``contribution="partial"``   d_j · (Σ̂⁻¹d)_j; sums to D², but can be negative.

Rows with any missing variable score NaN (no partially missing rows occur in X; the 59 outage rows miss all three).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


class Mahalanobis:
    def __init__(self, threshold: str = "F", contribution: str = "rbc"):
        if threshold not in ("F", "validation"):
            raise ValueError(f"unknown threshold {threshold!r}")
        if contribution not in ("rbc", "whitened", "partial"):
            raise ValueError(f"unknown contribution {contribution!r}")
        self.threshold_kind, self.contribution = threshold, contribution

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "Mahalanobis":
        Xt = X.dropna()
        self.columns = list(X.columns)
        self.n, self.p = Xt.shape
        self.mean = Xt.mean().to_numpy()
        self.cov = np.cov(Xt.to_numpy(), rowvar=False, ddof=1)
        self.prec = np.linalg.inv(self.cov)
        w, V = np.linalg.eigh(self.cov)
        self.cond = float(w.max() / w.min())
        self.inv_sqrt = V @ np.diag(w ** -0.5) @ V.T          # symmetric Σ̂^{-1/2}
        return self

    def calibrate(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "Mahalanobis":
        self.val_scores = self.score(X).dropna().to_numpy()
        return self

    def _dev(self, X: pd.DataFrame) -> np.ndarray:
        return X[self.columns].to_numpy(dtype=float) - self.mean

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        d = self._dev(X)
        if self.contribution == "rbc":
            c = (d @ self.prec) ** 2 / np.diag(self.prec)
        elif self.contribution == "whitened":
            c = (d @ self.inv_sqrt) ** 2
        else:
            c = d * (d @ self.prec)
        return pd.DataFrame(c, index=X.index, columns=self.columns)

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        d = self._dev(X)
        return pd.Series(np.einsum("ij,jk,ik->i", d, self.prec, d), index=X.index, name="score")

    def threshold(self, alpha: float) -> float:
        if self.threshold_kind == "validation":
            return float(np.quantile(self.val_scores, 1 - alpha))
        n, p = self.n, self.p
        return float(p * (n + 1) * (n - 1) / (n * (n - p)) * stats.f.isf(alpha, p, n - p))
