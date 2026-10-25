"""Method 03 — robust Mahalanobis distance with the Minimum Covariance Determinant (``METHODOLOGY.md`` §4.3).

Same score and explanation as method 02 (``detectors.mahalanobis``: D², RBC / whitened / partial contributions), but μ̂, Σ̂
come from the reweighted MCD (Rousseeuw 1984; FastMCD, Rousseeuw & Van Driessen 1999) via
``sklearn.covariance.MinCovDet``:

1. raw MCD: the h-subset of training rows with the smallest det(Σ), h = ``support_fraction`` · n;
2. consistency correction of the raw Σ̂ (Croux & Haesbroeck 1999), so it estimates Σ at the Gaussian;
3. reweighting: rows with raw robust D² ≤ χ²ₚ(0.975) are kept, μ̂, Σ̂ recomputed on them and corrected again.

``support_fraction=0.75`` — h ≈ 0.75 n: efficient when contamination is well below 25 % (training rows are QC-cleaned, D9/D18).
``support_fraction=None`` — sklearn default h = (n + p + 1) / 2: maximal breakdown point (≈ 50 %).

Threshold: χ²ₚ(1 − α) (asymptotic; n ≈ 23,000 per compartment) or, as in method 02, a validation quantile.
``support_`` (rows kept by the reweighting) is stored as a boolean Series on the training index for diagnostics.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.covariance import MinCovDet

from greenhouse_ad.detectors.mahalanobis import Mahalanobis

SEED = 0


class RobustMCD(Mahalanobis):
    def __init__(self, support_fraction: float | None = 0.75, threshold: str = "chi2", contribution: str = "rbc"):
        if threshold not in ("chi2", "validation"):
            raise ValueError(f"unknown threshold {threshold!r}")
        super().__init__("validation", contribution)
        self.threshold_kind, self.support_fraction = threshold, support_fraction

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "RobustMCD":
        Xt = X.dropna()
        self.columns = list(X.columns)
        self.n, self.p = Xt.shape
        mcd = MinCovDet(support_fraction=self.support_fraction, random_state=SEED).fit(Xt.to_numpy())
        self.mean, self.cov = mcd.location_, mcd.covariance_
        self.raw_mean, self.raw_cov = mcd.raw_location_, mcd.raw_covariance_
        self.support_ = pd.Series(mcd.support_, index=Xt.index, name="support")
        self.prec = np.linalg.inv(self.cov)
        w, V = np.linalg.eigh(self.cov)
        self.cond = float(w.max() / w.min())
        self.inv_sqrt = V @ np.diag(w ** -0.5) @ V.T
        return self

    def threshold(self, alpha: float) -> float:
        if self.threshold_kind == "validation":
            return super().threshold(alpha)
        return float(stats.chi2.isf(alpha, self.p))
