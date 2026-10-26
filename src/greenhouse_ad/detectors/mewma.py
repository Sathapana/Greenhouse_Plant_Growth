"""Method 07 — multivariate control charts on context residuals (``METHODOLOGY.md`` §4.7): MEWMA and MCUSUM.

Input (``residual``): ``"static"`` — the static residual of method 06 (``residual_based.StaticResidual``: regime dummies,
``features.diurnal`` (D21), instantaneous weather, climate set-points), which keeps a persistent offset that the chart can
accumulate (the VARX innovation forgets it after one step; method 06, EXP-2026-10-25-013); or ``"varx"`` — the VARX(p) one-step
innovation (zero-mean, nearly independent). MCUSUM on the static residual is unstable: those residuals are strongly
autocorrelated with week-level offsets above k, so S_t grows almost without bound and never resets.

``MEWMA`` (Lowry et al. 1992)   Z_t = λ e_t + (1 − λ) Z_{t−1},  T²_t = Z_tᵀ Σ_Z⁻¹ Z_t.
                                The textbook Σ_Z = λ/(2 − λ) Σ_e assumes independent residuals; the static residuals are strongly
                                autocorrelated (lag-1 ≈ 0.9), so Σ_Z is the empirical covariance of Z on the training rows
                                (``sigma_ratio`` reports det(Σ_Z empirical) / det(λ/(2−λ) Σ_e)).
``MCUSUM`` (Crosier 1988)       on whitened residuals w_t = Σ_e^{-1/2} e_t: C_t = ‖S_{t−1} + w_t‖;
                                S_t = 0 if C_t ≤ k, else (S_{t−1} + w_t)(1 − k / C_t); statistic Y_t² = ‖S_t‖² (k = reference value).
                                Computed as D² of Σ_e^{1/2} S_t (original units) with Σ_e⁻¹, so RBC applies unchanged.

Score: −log10 of the tail probability of the chart statistic, threshold −log10 α — ``tail="training"`` (the statistic's own
training distribution, as in methods 05/06) or ``tail="validation"`` (the §4.7 "threshold on clean validation data", via the
``calibrate`` hook of ``greenhouse_ad.evaluate``). ``explain``: reconstruction-based contributions (Alcalá & Qin 2009) of
the chart vector (Z_t with Σ_Z; S_t with its training covariance).

Charts run on the regular 5-min grid of the rows passed in. A missing residual (outage, gap, rows not passed during fitting)
leaves the chart state unchanged and gets no score.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from greenhouse_ad.detectors.regime_conditional import _d2, _rbc
from greenhouse_ad.detectors.residual_based import STEP, StaticResidual, VARX

LN10 = np.log(10)


def _grid(R: pd.DataFrame) -> pd.DataFrame:
    return R.reindex(pd.date_range(R.index.min(), R.index.max(), freq=STEP))


def ewma(A: np.ndarray, lam: float) -> np.ndarray:
    """Z_t = λ a_t + (1 − λ) Z_{t−1}, Z_0 = 0; rows with any NaN keep the previous state and return NaN."""
    Z = np.full_like(A, np.nan)
    z = np.zeros(A.shape[1])
    for t in range(len(A)):
        a = A[t]
        if np.isnan(a).any():
            continue
        z = lam * a + (1 - lam) * z
        Z[t] = z
    return Z


def mcusum(W: np.ndarray, k: float) -> np.ndarray:
    """Crosier's MCUSUM vector S_t on whitened rows; NaN rows keep the state and return NaN."""
    S = np.full_like(W, np.nan)
    s = np.zeros(W.shape[1])
    for t in range(len(W)):
        w = W[t]
        if np.isnan(w).any():
            continue
        v = s + w
        c = np.sqrt(v @ v)
        s = np.zeros_like(v) if c <= k else v * (1 - k / c)
        S[t] = s
    return S


class _Chart:
    empirical_cov = True        # MEWMA: Σ of the chart vector from training; MCUSUM: Σ_e (D² = ‖S_t‖²)

    def __init__(self, tail: str, setpoints: bool | tuple[str, ...], residual: str):
        if tail not in ("training", "validation"):
            raise ValueError(f"unknown tail {tail!r}")
        if residual not in ("static", "varx"):
            raise ValueError(f"unknown residual {residual!r}")
        self.tail, self.setpoints, self.residual = tail, setpoints, residual

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None):
        self.columns = list(X.columns)
        base = StaticResidual("empirical", self.setpoints) if self.residual == "static" else VARX(setpoints=self.setpoints)
        self.base = base.fit(X, context)
        R = self.base.residuals(X, context)
        self.cov_e = self.base.cov
        w, V = np.linalg.eigh(self.cov_e)
        self.inv_sqrt_e = V @ np.diag(w ** -0.5) @ V.T
        self.sqrt_e = V @ np.diag(w ** 0.5) @ V.T
        Vt = self._vector(_grid(R)).reindex(R.index).to_numpy()
        Vt = Vt[~np.isnan(Vt).any(axis=1)]
        self.cov_v = np.cov(Vt, rowvar=False) if self.empirical_cov else self.cov_e
        self.prec_v = np.linalg.inv(self.cov_v)
        self._sorted = np.sort(_d2(Vt, self.prec_v))
        return self

    def calibrate(self, X: pd.DataFrame, context: pd.DataFrame | None = None):
        if self.tail == "validation":
            d = self.statistic(X, context).dropna().to_numpy()
            self._sorted = np.sort(d)
        return self

    def vectors(self, X: pd.DataFrame, context: pd.DataFrame) -> pd.DataFrame:
        R = self.base.residuals(X, context)
        return self._vector(_grid(R)).reindex(R.index)

    def statistic(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(_d2(self.vectors(X, context).to_numpy(), self.prec_v), index=X.index, name="chart")

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        d = self.statistic(X, context).to_numpy()
        above = len(self._sorted) - np.searchsorted(self._sorted, d, side="left")
        out = np.where(np.isnan(d), np.nan, -np.log10((above + 1) / (len(self._sorted) + 1)))
        return pd.Series(out, index=X.index, name="score")

    def threshold(self, alpha: float) -> float:
        return float(-np.log10(alpha))

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        return pd.DataFrame(_rbc(self.vectors(X, context).to_numpy(), self.prec_v), index=X.index, columns=self.columns)


class MEWMA(_Chart):
    def __init__(self, lam: float = 0.05, tail: str = "training", setpoints: bool | tuple[str, ...] = True, residual: str = "static"):
        super().__init__(tail, setpoints, residual)
        self.lam = lam

    def _vector(self, R: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame(ewma(R.to_numpy(float), self.lam), index=R.index, columns=self.columns)

    @property
    def sigma_ratio(self) -> float:
        """det(Σ_Z empirical) / det(λ/(2 − λ) Σ_e) — > 1 when the residuals are positively autocorrelated."""
        return float(np.linalg.det(self.cov_v) / np.linalg.det(self.lam / (2 - self.lam) * self.cov_e))


class MCUSUM(_Chart):
    empirical_cov = False

    def __init__(self, k: float = 0.5, tail: str = "training", setpoints: bool | tuple[str, ...] = True, residual: str = "static"):
        super().__init__(tail, setpoints, residual)
        self.k = k

    def _vector(self, R: pd.DataFrame) -> pd.DataFrame:
        W = R.to_numpy(float) @ self.inv_sqrt_e
        return pd.DataFrame(mcusum(W, self.k) @ self.sqrt_e, index=R.index, columns=self.columns)
