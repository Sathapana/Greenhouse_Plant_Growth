"""Method 04 — PCA-based multivariate statistical process control (``METHODOLOGY.md`` §4.4), the H3 test.

X is standardised with the training mean and sd; PCA of the training correlation matrix gives loadings P (p × p) and
eigenvalues λ₁ ≥ … ≥ λₚ. With the first k components (z = standardised row, t = Pₖᵀz, ẑ = Pₖt):

    T²  = Σᵢ₌₁ᵏ tᵢ² / λᵢ      unusual *within* the correlation structure
    SPE = ‖z − ẑ‖²           distance *from* the structure (correlation breaks)

Tail probabilities (Gaussian data, μ̂, Σ̂ from n training rows):

    T²:  k(n+1)(n−1) / (n(n−k)) · F(k, n−k)       (prediction distribution of a new row, as in method 02)
    SPE: g · χ²_h, g = θ₂/θ₁, h = θ₁²/θ₂, θᵢ = Σⱼ₌ₖ₊₁ᵖ λⱼⁱ   (Box 1954; Nomikos & MacGregor 1995) — exact for one residual
         component; ``spe_limit_jm`` gives the Jackson–Mudholkar (1979) limit for comparison.

One score for the protocol: ``score`` = max(−log10 p_T², −log10 p_SPE); ``threshold(α)`` = −log10(α/2) — Bonferroni over the
two statistics, so the joint false-alarm rate is at most α. ``stats`` returns both statistics and their −log10 p.

``explain`` — reconstruction-based contributions (Alcalá & Qin 2009) of the statistic that dominates the row:
    RBC_j(T²)  = (M z)_j² / M_jj,  M = Pₖ Λₖ⁻¹ Pₖᵀ
    RBC_j(SPE) = (C̃ z)_j² / C̃_jj, C̃ = I − Pₖ Pₖᵀ
``explain_parts`` returns both. With k = p − 1 the residual space is one direction p, so RBC_j(SPE) = (pᵀz)² for every j: SPE
alarms cannot be attributed to a variable (ties; the top-1 is arbitrary).

Choice of k (§4.4: "decided on validation data"): ``k=None`` selects k ∈ {1, …, p−1} in ``calibrate`` (the hook
``greenhouse_ad.evaluate`` calls with the clean validation rows) by element-wise PRESS (Bro et al. 2008): every variable of
every validation row is predicted from the *other* variables through the k-component model; k with the smallest mean squared
prediction error wins. (Plain reconstruction error always falls with k, so it cannot choose.) k = p would leave SPE ≡ 0 and
reduce to method 02.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from greenhouse_ad.tails import chi2_logsf, f_logsf

LN10 = np.log(10)


class PCAMSPC:
    def __init__(self, k: int | None = None):
        self.k_fixed = k

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "PCAMSPC":
        Xt = X.dropna()
        self.columns = list(X.columns)
        self.n, self.p = Xt.shape
        self.mean, self.sd = Xt.mean().to_numpy(), Xt.std().to_numpy()
        Z = (Xt.to_numpy() - self.mean) / self.sd
        lam, P = np.linalg.eigh(np.cov(Z, rowvar=False, ddof=1))
        order = np.argsort(lam)[::-1]
        self.lam, self.P = lam[order], P[:, order]
        self._set_k(self.k_fixed if self.k_fixed is not None else self.p - 1)
        return self

    def _set_k(self, k: int) -> None:
        if not 1 <= k < self.p:
            raise ValueError(f"k must be in 1 … {self.p - 1}")
        self.k = k
        Pk = self.P[:, :k]
        self.M = Pk @ np.diag(1 / self.lam[:k]) @ Pk.T
        self.Ct = np.eye(self.p) - Pk @ Pk.T
        theta = [np.sum(self.lam[k:] ** i) for i in (1, 2, 3)]
        self.theta = theta
        self.g, self.h = theta[1] / theta[0], theta[0] ** 2 / theta[1]
        self.t2_scale = k * (self.n + 1) * (self.n - 1) / (self.n * (self.n - k))

    def press(self, X: pd.DataFrame) -> pd.Series:
        """Element-wise PRESS per k (mean squared error of predicting each standardised variable from the others)."""
        Z = self._z(X.dropna())
        out = {}
        for k in range(1, self.p):
            err = []
            for j in range(self.p):
                rest = [i for i in range(self.p) if i != j]
                t = Z[:, rest] @ np.linalg.pinv(self.P[rest, :k]).T
                err.append((Z[:, j] - t @ self.P[j, :k]) ** 2)
            out[k] = float(np.mean(err))
        return pd.Series(out, name="PRESS")

    def calibrate(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "PCAMSPC":
        if self.k_fixed is None:
            self.press_ = self.press(X)
            self._set_k(int(self.press_.idxmin()))
        return self

    def _z(self, X: pd.DataFrame) -> np.ndarray:
        return (X[self.columns].to_numpy(dtype=float) - self.mean) / self.sd

    def stats(self, X: pd.DataFrame) -> pd.DataFrame:
        Z = self._z(X)
        t = Z @ self.P[:, :self.k]
        t2 = np.sum(t ** 2 / self.lam[:self.k], axis=1)
        spe = np.sum((Z - t @ self.P[:, :self.k].T) ** 2, axis=1)
        nan = np.isnan(Z).any(axis=1)
        t2[nan], spe[nan] = np.nan, np.nan
        return pd.DataFrame({"T2": t2, "SPE": spe,
                             "logp_T2": -f_logsf(t2 / self.t2_scale, self.k, self.n - self.k) / LN10,
                             "logp_SPE": -chi2_logsf(spe / self.g, self.h) / LN10}, index=X.index)

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        s = self.stats(X)
        return np.maximum(s["logp_T2"], s["logp_SPE"]).rename("score")

    def threshold(self, alpha: float) -> float:
        return float(-np.log10(alpha / 2))

    def t2_limit(self, alpha: float) -> float:
        return float(self.t2_scale * stats.f.isf(alpha, self.k, self.n - self.k))

    def spe_limit(self, alpha: float) -> float:
        return float(self.g * stats.chi2.isf(alpha, self.h))

    def spe_limit_jm(self, alpha: float) -> float:
        t1, t2, t3 = self.theta
        h0 = 1 - 2 * t1 * t3 / (3 * t2 ** 2)
        c = stats.norm.isf(alpha)
        return float(t1 * (c * np.sqrt(2 * t2 * h0 ** 2) / t1 + 1 + t2 * h0 * (h0 - 1) / t1 ** 2) ** (1 / h0))

    def explain_parts(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> dict[str, pd.DataFrame]:
        Z = self._z(X)
        t2 = (Z @ self.M) ** 2 / np.diag(self.M)
        spe = (Z @ self.Ct) ** 2 / np.diag(self.Ct)
        return {"T2": pd.DataFrame(t2, index=X.index, columns=self.columns),
                "SPE": pd.DataFrame(spe, index=X.index, columns=self.columns)}

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        parts = self.explain_parts(X)
        s = self.stats(X)
        use_spe = (s["logp_SPE"] > s["logp_T2"]).to_numpy()[:, None]
        return pd.DataFrame(np.where(use_spe, parts["SPE"], parts["T2"]), index=X.index, columns=self.columns)
