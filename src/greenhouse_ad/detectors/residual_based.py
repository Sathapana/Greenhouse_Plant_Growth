"""Method 06 — residual-based detectors (``METHODOLOGY.md`` §4.6): model X from context and its own past, score the residual.

All build on the context regression of method 05 (``regime_conditional.ContextRegression``: regime dummies, UTC-hour harmonics
``features.diurnal`` (D21), instantaneous weather) and add the climate set-points (``features.SETPOINT_COLS``; context per D6;
EXP-2026-10-25-011: CO₂ R² 0.47 → 0.69). Actuators stay excluded (they react to X within the step, D13).

``StaticResidual``  e_t = x_t − B c_t                                     (no dynamics; isolates the set-point gain)
``VARX``            e_t = x_t − (a + Σᵢ₌₁ᵖ Aᵢ x_{t−i} + B c_t)            one-step innovation; p by BIC from ``P_CANDIDATES``
``KalmanLevel``     r_t = x_t − B c_t = μ_t + ε_t,  μ_t = μ_{t−1} + η_t   per variable (local level, MLE of σ²_ε, σ²_η with
                    ``statsmodels`` ``UnobservedComponents`` on the training residuals); steady-state Kalman filter,
                    innovation v_t = r_t − μ̂_{t|t−1}; gain K = P/(P + 1), P = (q + √(q² + 4q))/2, q = σ²_η/σ²_ε.

Score: D² of the residual / innovation vector with its training covariance, as −log10 of a tail probability (threshold
−log10 α) — ``tail="empirical"`` (training distribution of the same statistic; heavy tails, EXP-2026-10-25-011/012) or
``tail="chi2"`` (χ²ₚ, the §4.6 claim for whitened innovations; ``greenhouse_ad.tails`` — innovations reach D² ≈ 10⁴,
where the classic scipy log tail underflows). ``explain``: reconstruction-based contributions (Alcalá & Qin
2009) of that D².

Lags and the filter run on the regular 5-min grid of the rows passed in: a lag whose row is missing (gap, outage, a split
boundary during fitting) is NaN → no score for that row; the Kalman level is carried over gaps without update. Injected values
enter later predictions exactly as a fault would in deployment.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.structural import UnobservedComponents

from greenhouse_ad.detectors.regime_conditional import ContextRegression, _d2, _rbc
from greenhouse_ad.features import SETPOINT_COLS
from greenhouse_ad.tails import chi2_logsf

STEP = pd.Timedelta("5min")
P_CANDIDATES: tuple[int, ...] = (1, 2, 3, 6, 12)
LN10 = np.log(10)


def exog(context: pd.DataFrame, setpoints: bool | tuple[str, ...] = True) -> pd.DataFrame:
    """Context design + set-points: ``True`` = all ``SETPOINT_COLS``, ``False`` / ``()`` = none, a tuple = those columns
    (e.g. the exogenous-only set of the leakage check, EXP-2026-10-26-003)."""
    F = ContextRegression.design(context)
    cols = list(SETPOINT_COLS) if setpoints is True else list(setpoints or ())
    return pd.concat([F, context[cols]], axis=1) if cols else F


def lags(X: pd.DataFrame, p: int) -> pd.DataFrame:
    """Columns ``<var>_l<k>``, k = 1 … p: value k steps (5 min) earlier on the time grid; NaN where that row is absent."""
    out = {}
    for k in range(1, p + 1):
        prev = X.reindex(X.index - k * STEP).to_numpy()
        for j, c in enumerate(X.columns):
            out[f"{c}_l{k}"] = prev[:, j]
    return pd.DataFrame(out, index=X.index)


class _ResidualDetector:
    """Shared scoring: residual D² with the training covariance, empirical or χ² tail."""

    def _init_tail(self, tail: str) -> None:
        if tail not in ("empirical", "chi2"):
            raise ValueError(f"unknown tail {tail!r}")
        self.tail = tail

    def _finish_fit(self, E: np.ndarray) -> None:
        E = E[~np.isnan(E).any(axis=1)]
        self.n_fit = len(E)
        self.cov = np.cov(E, rowvar=False)
        self.prec = np.linalg.inv(self.cov)
        self._sorted = np.sort(_d2(E, self.prec))

    def _logp(self, d: np.ndarray) -> np.ndarray:
        if self.tail == "chi2":
            return -chi2_logsf(d, len(self.columns)) / LN10
        above = len(self._sorted) - np.searchsorted(self._sorted, d, side="left")
        return np.where(np.isnan(d), np.nan, -np.log10((above + 1) / (len(self._sorted) + 1)))

    def statistic(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(_d2(self.residuals(X, context).to_numpy(), self.prec), index=X.index, name="D2")

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(self._logp(self.statistic(X, context).to_numpy()), index=X.index, name="score")

    def threshold(self, alpha: float) -> float:
        return float(-np.log10(alpha))

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        return pd.DataFrame(_rbc(self.residuals(X, context).to_numpy(), self.prec), index=X.index, columns=self.columns)


def _ols(Y: np.ndarray, A: np.ndarray) -> np.ndarray:
    return np.linalg.lstsq(np.column_stack([np.ones(len(A)), A]), Y, rcond=None)[0]


def _pred(A: np.ndarray, coef: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(A)), A]) @ coef


class StaticResidual(_ResidualDetector):
    def __init__(self, tail: str = "empirical", setpoints: bool | tuple[str, ...] = True):
        self._init_tail(tail)
        self.setpoints = setpoints

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "StaticResidual":
        self.columns = list(X.columns)
        F = exog(context.reindex(X.index), self.setpoints)
        ok = (X.notna().all(axis=1) & F.notna().all(axis=1)).to_numpy()
        self.coef = _ols(X.to_numpy(float)[ok], F.to_numpy(float)[ok])
        self._finish_fit(self.residuals(X[ok], context).to_numpy())
        return self

    def residuals(self, X: pd.DataFrame, context: pd.DataFrame) -> pd.DataFrame:
        F = exog(context.reindex(X.index), self.setpoints).to_numpy(float)
        return pd.DataFrame(X[self.columns].to_numpy(float) - _pred(F, self.coef), index=X.index, columns=self.columns)


class VARX(_ResidualDetector):
    def __init__(self, p: int | None = None, tail: str = "empirical", setpoints: bool | tuple[str, ...] = True,
                 candidates: tuple[int, ...] = P_CANDIDATES):
        self._init_tail(tail)
        self.p_fixed, self.setpoints, self.candidates = p, setpoints, candidates

    def _design(self, X: pd.DataFrame, context: pd.DataFrame, p: int) -> pd.DataFrame:
        return pd.concat([lags(X[self.columns], p), exog(context.reindex(X.index), self.setpoints)], axis=1)

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "VARX":
        self.columns = list(X.columns)
        pmax = self.p_fixed or max(self.candidates)
        full = self._design(X, context, pmax)
        ok = (X.notna().all(axis=1) & full.notna().all(axis=1)).to_numpy()   # same rows for every candidate order
        Y = X.to_numpy(float)[ok]
        n, k = Y.shape
        bic = {}
        for p in ([self.p_fixed] if self.p_fixed else self.candidates):
            D = self._design(X, context, p).to_numpy(float)[ok]
            coef = _ols(Y, D)
            E = Y - _pred(D, coef)
            S = np.cov(E, rowvar=False, ddof=0)
            bic[p] = n * np.log(np.linalg.det(S)) + coef.size * np.log(n)
        self.bic = pd.Series(bic, name="BIC")
        self.p = int(self.bic.idxmin())
        D = self._design(X, context, self.p)
        ok = (X.notna().all(axis=1) & D.notna().all(axis=1)).to_numpy()
        self.coef = _ols(X.to_numpy(float)[ok], D.to_numpy(float)[ok])
        self._finish_fit(self.residuals(X, context).to_numpy()[ok])
        return self

    def residuals(self, X: pd.DataFrame, context: pd.DataFrame) -> pd.DataFrame:
        D = self._design(X, context, self.p).to_numpy(float)
        return pd.DataFrame(X[self.columns].to_numpy(float) - _pred(D, self.coef), index=X.index, columns=self.columns)


class KalmanLevel(_ResidualDetector):
    def __init__(self, tail: str = "empirical", setpoints: bool | tuple[str, ...] = True):
        self._init_tail(tail)
        self.setpoints = setpoints

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "KalmanLevel":
        self.columns = list(X.columns)
        self.static = StaticResidual("empirical", self.setpoints).fit(X, context)
        R = self.static.residuals(X, context)
        grid = pd.date_range(R.index.min(), R.index.max(), freq=STEP)
        Rg = R.reindex(grid)                                                   # gaps → missing observations
        self.q, self.gain = {}, {}
        for c in self.columns:
            res = UnobservedComponents(Rg[c].to_numpy(), level="llevel").fit(disp=False)
            par = dict(zip(res.param_names, res.params))
            s_eps, s_eta = par["sigma2.irregular"], par["sigma2.level"]
            q = s_eta / s_eps
            P = (q + np.sqrt(q * q + 4 * q)) / 2
            self.q[c], self.gain[c] = q, P / (P + 1)
        self._finish_fit(self._innovations(Rg).reindex(R.index).to_numpy())
        return self

    def _innovations(self, R: pd.DataFrame) -> pd.DataFrame:
        A = R.to_numpy(float)
        K = np.array([self.gain[c] for c in self.columns])
        level = np.zeros(A.shape[1])
        out = np.full_like(A, np.nan)
        for t in range(len(A)):
            r = A[t]
            v = r - level
            ok = ~np.isnan(r)
            out[t, ok] = v[ok]
            level[ok] = level[ok] + K[ok] * v[ok]
        return pd.DataFrame(out, index=R.index, columns=self.columns)

    def residuals(self, X: pd.DataFrame, context: pd.DataFrame) -> pd.DataFrame:
        R = self.static.residuals(X, context)
        grid = pd.date_range(R.index.min(), R.index.max(), freq=STEP)
        return self._innovations(R.reindex(grid)).reindex(R.index)
