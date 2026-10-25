"""Method 05 — regime-conditional models (``METHODOLOGY.md`` §4.5).

Three ways of conditioning "normal" on the operating state; all score −log10 of a tail probability, so one threshold
``threshold(α) = −log10 α`` applies across regimes and models:

``RegimeGaussian``      (a) known regimes (D13, sun × lamps): separate μ_r, Σ_r of X; D²_r with the row's regime. Regimes with
                        fewer than ``MIN_REGIME_ROWS`` training rows, and rows with a missing regime, use the global model.
``ContextRegression``   conditional mean of X on regime dummies, the UTC-hour harmonics (``features.diurnal``, D21) and the
                        instantaneous weather (``WEATHER_X``) — the context that removes the day/season structure
                        (EXP-2026-10-25-011); D² of the residual with the residual covariance. Actuators are excluded
                        (feedback, D13); set-points are left to branch 06.
``GMMDetector``         (b) unknown regimes: Gaussian mixture on X (standardised), number of components 1 … 24 by BIC;
                        statistic −log p(x). On these data BIC keeps falling to ≈ 20–24 components (the mixture becomes
                        a flexible density estimate rather than a few interpretable regimes).

Tail probability of the statistic d:

``tail="empirical"``  (#training rows of the same model with statistic ≥ d, + 1) / (n + 1) — the training distribution of the
                      statistic itself (conditioned residuals are heavy-tailed: χ² limits alarm 2–4× nominal, EXP-2026-10-25-011;
                      validation quantiles are distorted by the wind-down block, D15). Floor 1 / (n + 1).
``tail="F"``          Gaussian prediction distribution p(n+1)(n−1)/(n(n−p)) · F(p, n−p) with the model's n (not for the GMM).

``explain``: reconstruction-based contributions (Alcalá & Qin 2009) of the D² under the row's model — the regime's Σ_r, the
residual covariance, or the covariance of the GMM component with the largest responsibility.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture

from greenhouse_ad.features import REGIMES, diurnal
from greenhouse_ad.tails import f_logsf

MIN_REGIME_ROWS = 500
WEATHER_X: tuple[str, ...] = ("Iglob", "Tout", "AbsHumOut", "Windsp")
SEED = 0
LN10 = np.log(10)


def _d2(D: np.ndarray, prec: np.ndarray) -> np.ndarray:
    return np.einsum("ij,jk,ik->i", D, prec, D)


def _rbc(D: np.ndarray, prec: np.ndarray) -> np.ndarray:
    return (D @ prec) ** 2 / np.diag(prec)


class _Tail:
    """Empirical or F tail probability of a statistic, per model key."""

    def _fit_tail(self, key, train_stat: np.ndarray, n: int) -> None:
        self._sorted[key] = np.sort(train_stat[~np.isnan(train_stat)])
        self._n[key] = n

    def _logp(self, key, d: np.ndarray) -> np.ndarray:
        if self.tail == "F":
            n, p = self._n[key], self.p
            scale = p * (n + 1) * (n - 1) / (n * (n - p))
            return -f_logsf(d / scale, p, n - p) / LN10
        ref = self._sorted[key]
        above = len(ref) - np.searchsorted(ref, d, side="left")        # #train ≥ d
        out = -np.log10((above + 1) / (len(ref) + 1))
        return np.where(np.isnan(d), np.nan, out)

    def threshold(self, alpha: float) -> float:
        return float(-np.log10(alpha))


class RegimeGaussian(_Tail):
    def __init__(self, tail: str = "empirical"):
        if tail not in ("empirical", "F"):
            raise ValueError(f"unknown tail {tail!r}")
        self.tail = tail

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "RegimeGaussian":
        self.columns = list(X.columns)
        self.p = X.shape[1]
        reg = context["regime"].astype("string").reindex(X.index)
        ok = X.notna().all(axis=1)
        self.models, self._sorted, self._n = {}, {}, {}
        groups = {None: ok.to_numpy()}
        for r in REGIMES:
            m = (ok & (reg == r).fillna(False)).to_numpy()
            if m.sum() >= MIN_REGIME_ROWS:
                groups[r] = m
        for key, m in groups.items():
            Xg = X.to_numpy(float)[m]
            mu, cov = Xg.mean(axis=0), np.cov(Xg, rowvar=False)
            prec = np.linalg.inv(cov)
            self.models[key] = (mu, cov, prec)
            self._fit_tail(key, _d2(Xg - mu, prec), int(m.sum()))
        return self

    def _keys(self, X: pd.DataFrame, context: pd.DataFrame | None) -> np.ndarray:
        if context is None:
            return np.full(len(X), None, dtype=object)
        reg = context["regime"].astype("string").reindex(X.index)
        return np.array([r if (isinstance(r, str) and r in self.models) else None for r in reg.fillna("").tolist()],
                        dtype=object)

    def _apply(self, X, context, fn):
        keys, A = self._keys(X, context), X[self.columns].to_numpy(float)
        out = None
        for key in set(keys.tolist()):
            m = keys == key
            mu, cov, prec = self.models[key]
            val = fn(key, A[m] - mu, prec)
            if out is None:
                out = np.full((len(X),) + val.shape[1:], np.nan)
            out[m] = val
        return out

    def statistic(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(self._apply(X, context, lambda k, D, P: _d2(D, P)), index=X.index, name="D2")

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(self._apply(X, context, lambda k, D, P: self._logp(k, _d2(D, P))), index=X.index, name="score")

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        return pd.DataFrame(self._apply(X, context, lambda k, D, P: _rbc(D, P)), index=X.index, columns=self.columns)


class ContextRegression(_Tail):
    def __init__(self, tail: str = "empirical"):
        if tail not in ("empirical", "F"):
            raise ValueError(f"unknown tail {tail!r}")
        self.tail = tail

    @staticmethod
    def design(context: pd.DataFrame) -> pd.DataFrame:
        reg = pd.get_dummies(context["regime"], dtype=float).reindex(columns=list(REGIMES[1:]), fill_value=0.0)
        reg = reg.where(context["regime"].notna())
        return pd.concat([reg, diurnal(context.index), context[list(WEATHER_X)]], axis=1)

    def _resid(self, X: pd.DataFrame, context: pd.DataFrame) -> np.ndarray:
        F = self.design(context.reindex(X.index)).to_numpy(float)
        A = np.column_stack([np.ones(len(F)), F])
        return X[self.columns].to_numpy(float) - A @ self.coef

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "ContextRegression":
        self.columns = list(X.columns)
        self.p = X.shape[1]
        F = self.design(context.reindex(X.index))
        ok = (X.notna().all(axis=1) & F.notna().all(axis=1)).to_numpy()
        A = np.column_stack([np.ones(ok.sum()), F.to_numpy(float)[ok]])
        self.coef = np.linalg.lstsq(A, X.to_numpy(float)[ok], rcond=None)[0]
        E = self._resid(X[ok], context)
        self.cov = np.cov(E, rowvar=False)
        self.prec = np.linalg.inv(self.cov)
        self._sorted, self._n = {}, {}
        self._fit_tail(None, _d2(E, self.prec), int(ok.sum()))
        return self

    def residuals(self, X: pd.DataFrame, context: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame(self._resid(X, context), index=X.index, columns=self.columns)

    def statistic(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(_d2(self._resid(X, context), self.prec), index=X.index, name="D2")

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(self._logp(None, self.statistic(X, context).to_numpy()), index=X.index, name="score")

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        return pd.DataFrame(_rbc(self._resid(X, context), self.prec), index=X.index, columns=self.columns)


class GMMDetector(_Tail):
    def __init__(self, max_components: int = 24, n_init: int = 2):
        self.max_components, self.n_init, self.tail = max_components, n_init, "empirical"

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "GMMDetector":
        self.columns = list(X.columns)
        self.p = X.shape[1]
        A = X.dropna().to_numpy(float)
        self.mean, self.sd = A.mean(axis=0), A.std(axis=0)                   # standardise for numerical conditioning
        Z = (A - self.mean) / self.sd
        fits = [GaussianMixture(k, covariance_type="full", n_init=self.n_init, random_state=SEED).fit(Z)
                for k in range(1, self.max_components + 1)]
        self.bic = pd.Series([g.bic(Z) for g in fits], index=range(1, self.max_components + 1), name="BIC")
        self.gmm = fits[int(self.bic.idxmin()) - 1]
        self.k = self.gmm.n_components
        self._sorted, self._n = {}, {}
        self._fit_tail(None, -self.gmm.score_samples(Z), len(Z))
        return self

    def _z(self, X: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        A = (X[self.columns].to_numpy(float) - self.mean) / self.sd
        ok = ~np.isnan(A).any(axis=1)
        return A, ok

    def statistic(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        Z, ok = self._z(X)
        out = np.full(len(X), np.nan)
        if ok.any():
            out[ok] = -self.gmm.score_samples(Z[ok])
        return pd.Series(out, index=X.index, name="neg_log_p")

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(self._logp(None, self.statistic(X).to_numpy()), index=X.index, name="score")

    def component(self, X: pd.DataFrame) -> pd.Series:
        Z, ok = self._z(X)
        out = np.full(len(X), np.nan)
        if ok.any():
            out[ok] = self.gmm.predict(Z[ok])
        return pd.Series(out, index=X.index, name="component")

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        Z, ok = self._z(X)
        out = np.full(Z.shape, np.nan)
        if ok.any():
            comp = self.gmm.predict(Z[ok])
            rows = np.flatnonzero(ok)
            for c in np.unique(comp):
                m = comp == c
                prec = np.linalg.inv(self.gmm.covariances_[c])
                out[rows[m]] = _rbc(Z[rows[m]] - self.gmm.means_[c], prec)
        return pd.DataFrame(out, index=X.index, columns=self.columns)
