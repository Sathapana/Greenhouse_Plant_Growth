"""Method 08 — black-box benchmarks (``METHODOLOGY.md`` §4.8): Isolation Forest, Local Outlier Factor, dense autoencoder.

Purpose: show whether the white-box methods are competitive — not a production candidate.

Features: X, optionally with the same exogenous context the white-box residual models use (``context=True``:
``residual_based.exog`` = regime dummies, ``features.diurnal`` (D21), instantaneous weather, climate set-points), standardised
with the training mean and sd. Actuators stay excluded (feedback, D13).

``IsolationForest``  scikit-learn, 200 trees (Liu et al. 2008); statistic = −``score_samples``. Splits are drawn inside the
                     training range, so every value beyond it is isolated at the depth of the most extreme training value
                     (scores saturate), and with many features a single variable is rarely split on (dilution).
``LOF``              scikit-learn ``LocalOutlierFactor(novelty=True)``, k = 20 (Breunig et al. 2000), fitted on a seeded
                     ``LOF_FIT_ROWS``-row subsample of the training rows; statistic = −``score_samples``.
``Autoencoder``      scikit-learn ``MLPRegressor`` trained to reproduce the standardised features through a bottleneck
                     (hidden layers 32–4–32, tanh, early stopping); statistic = D² of the reconstruction error of the X columns
                     with its training covariance (a nonlinear SPE).

Score: −log10 of the tail probability of the statistic, threshold −log10 α — ``tail="validation"`` (§4.8: "thresholds set
empirically on validation data", via the ``calibrate`` hook) or ``tail="training"`` (training rows; for LOF only the rows not used
for fitting, since novelty-mode scores of fitted rows are biased).

``explain`` — the contribution protocol where possible: the autoencoder gives RBC (Alcalá & Qin 2009) on the X reconstruction
error; Isolation Forest and LOF have no decomposition, so the contribution of variable j is the occlusion drop
max(0, stat(x) − stat(x with x_j replaced by its training mean)).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest as _IF
from sklearn.neighbors import LocalOutlierFactor
from sklearn.neural_network import MLPRegressor

from greenhouse_ad.detectors.regime_conditional import _d2, _rbc
from greenhouse_ad.detectors.residual_based import exog

SEED = 0
LOF_FIT_ROWS = 10_000


class _Benchmark:
    def __init__(self, tail: str = "validation", context: bool = True, setpoints: bool | tuple[str, ...] = True):
        if tail not in ("validation", "training"):
            raise ValueError(f"unknown tail {tail!r}")
        self.tail, self.use_context, self.setpoints = tail, context, setpoints

    def _features(self, X: pd.DataFrame, context: pd.DataFrame | None) -> pd.DataFrame:
        F = X[self.columns]
        if self.use_context:
            F = pd.concat([F, exog(context.reindex(X.index), self.setpoints)], axis=1)
        return F

    def _z(self, X: pd.DataFrame, context: pd.DataFrame | None) -> np.ndarray:
        return (self._features(X, context).to_numpy(float) - self.mean) / self.sd

    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None):
        self.columns = list(X.columns)
        F = self._features(X, context)
        ok = F.notna().all(axis=1).to_numpy()
        A = F.to_numpy(float)[ok]
        self.mean, sd = A.mean(axis=0), A.std(axis=0)
        self.sd = np.where(sd > 0, sd, 1.0)                                 # constant set-points stay constant (0)
        Z = (A - self.mean) / self.sd
        self._fit_model(Z)
        self._sorted = np.sort(self._train_stat(Z))
        return self

    def calibrate(self, X: pd.DataFrame, context: pd.DataFrame | None = None):
        if self.tail == "validation":
            self._sorted = np.sort(self.statistic(X, context).dropna().to_numpy())
        return self

    def _stat_rows(self, Z: np.ndarray) -> np.ndarray:
        out = np.full(len(Z), np.nan)
        ok = ~np.isnan(Z).any(axis=1)
        if ok.any():
            out[ok] = self._stat(Z[ok])
        return out

    def statistic(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        return pd.Series(self._stat_rows(self._z(X, context)), index=X.index, name="stat")

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        d = self.statistic(X, context).to_numpy()
        above = len(self._sorted) - np.searchsorted(self._sorted, d, side="left")
        out = np.where(np.isnan(d), np.nan, -np.log10((above + 1) / (len(self._sorted) + 1)))
        return pd.Series(out, index=X.index, name="score")

    def threshold(self, alpha: float) -> float:
        return float(-np.log10(alpha))

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        Z = self._z(X, context)
        base = self._stat_rows(Z)
        out = {}
        for j, c in enumerate(self.columns):                                # X columns come first in the features
            Zj = Z.copy()
            Zj[:, j] = 0.0                                                  # training mean in standardised units
            out[c] = np.maximum(base - self._stat_rows(Zj), 0.0)
        return pd.DataFrame(out, index=X.index)

    def _train_stat(self, Z: np.ndarray) -> np.ndarray:
        return self._stat(Z)


class IsolationForest(_Benchmark):
    def _fit_model(self, Z: np.ndarray) -> None:
        self.model = _IF(n_estimators=200, random_state=SEED).fit(Z)

    def _stat(self, Z: np.ndarray) -> np.ndarray:
        return -self.model.score_samples(Z)


class LOF(_Benchmark):
    def _fit_model(self, Z: np.ndarray) -> None:
        rng = np.random.default_rng(SEED)
        self.fit_rows = np.sort(rng.choice(len(Z), size=min(LOF_FIT_ROWS, len(Z)), replace=False))
        self.model = LocalOutlierFactor(n_neighbors=20, novelty=True).fit(Z[self.fit_rows])

    def _stat(self, Z: np.ndarray) -> np.ndarray:
        return -self.model.score_samples(Z)

    def _train_stat(self, Z: np.ndarray) -> np.ndarray:
        held = np.setdiff1d(np.arange(len(Z)), self.fit_rows)              # novelty scores of fitted rows are biased
        return self._stat(Z[held]) if len(held) else self._stat(Z)


class Autoencoder(_Benchmark):
    def _fit_model(self, Z: np.ndarray) -> None:
        self.model = MLPRegressor(hidden_layer_sizes=(32, 4, 32), activation="tanh", early_stopping=True,
                                  random_state=SEED, max_iter=200).fit(Z, Z)
        E = self._error(Z)
        self.cov = np.cov(E, rowvar=False)
        self.prec = np.linalg.inv(self.cov)

    def _error(self, Z: np.ndarray) -> np.ndarray:
        p = len(self.columns)
        return Z[:, :p] - self.model.predict(Z)[:, :p]

    def _stat(self, Z: np.ndarray) -> np.ndarray:
        return _d2(self._error(Z), self.prec)

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        Z = self._z(X, context)
        out = np.full((len(Z), len(self.columns)), np.nan)
        ok = ~np.isnan(Z).any(axis=1)
        if ok.any():
            out[ok] = _rbc(self._error(Z[ok]), self.prec)
        return pd.DataFrame(out, index=X.index, columns=self.columns)
