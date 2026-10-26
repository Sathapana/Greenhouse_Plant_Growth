import numpy as np
import pandas as pd
import pytest

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.regime_conditional import WEATHER_X
from greenhouse_ad.detectors.residual_based import KalmanLevel, StaticResidual, VARX, lags
from greenhouse_ad.features import REGIMES, SETPOINT_COLS

COLS = ["Tair", "logit_rh", "CO2air"]


def make(n, seed, ar=0.8, level_sd=0.0):
    """VARX(1): AR(1) in each variable with an Iglob effect on Tair (+ optional random-walk level), regular 5-min grid."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n, freq="5min", tz="UTC")
    C = pd.DataFrame({"regime": pd.Categorical(np.where(np.arange(n) % 288 < 144, "night", "day"), categories=list(REGIMES))},
                     index=idx)
    for w in WEATHER_X:
        C[w] = rng.normal(size=n)
    for s in SETPOINT_COLS:
        C[s] = 0.0
    e = rng.normal(size=(n, 3)) * [0.5, 0.2, 20.0]
    e[:, 0] += 2.0 * C["Iglob"].to_numpy()                   # exogenous effect inside the recursion (a true VARX(1))
    X = np.zeros((n, 3))
    for t in range(1, n):
        X[t] = ar * X[t - 1] + e[t]
    X += np.cumsum(rng.normal(size=(n, 3)) * level_sd * np.array([0.5, 0.2, 20.0]), axis=0)
    return pd.DataFrame(X + [20.0, 1.5, 600.0], index=idx, columns=COLS), C


def test_lags_follow_the_time_grid():
    X, _ = make(10, 0)
    L = lags(X.drop(X.index[4]), 2)                         # row 4 missing → lag 1 of row 5 and lag 2 of row 6 are NaN
    assert np.isnan(L.loc[X.index[5], "Tair_l1"]) and np.isnan(L.loc[X.index[6], "Tair_l2"])
    assert L.loc[X.index[6], "Tair_l1"] == X.loc[X.index[5], "Tair"]


@pytest.mark.parametrize("tail", ["empirical", "chi2"])
def test_varx_order_and_calibration(tail):
    X, C = make(30_000, 0)
    det = VARX(tail=tail, candidates=(1, 2, 3)).fit(X, C)
    assert isinstance(det, Detector) and det.p == 1                          # AR(1) data → BIC picks p = 1
    Xh, Ch = make(30_000, 1)
    rate = (det.score(Xh, Ch) > det.threshold(0.01)).mean()
    assert 0.008 < rate < 0.012                                              # Gaussian innovations: both tails valid


def test_varx_spike_is_attributed_and_static_is_autocorrelated():
    X, C = make(20_000, 0)
    v, s = VARX(p=1).fit(X, C), StaticResidual().fit(X, C)
    Ev, Es = v.residuals(X, C), s.residuals(X, C)
    assert abs(Ev["Tair"].autocorr(1)) < 0.05 and Es["Tair"].autocorr(1) > 0.7   # innovations whitened, static residuals not
    Xs = X.copy()
    Xs.iloc[10_000, 2] += 200.0                                              # 10σ CO₂ spike
    e = v.explain(Xs, C).iloc[10_000]
    assert e.idxmax() == "CO2air" and v.score(Xs, C).iloc[10_000] > v.threshold(0.001)


def test_kalman_level_tracks_a_random_walk():
    X, C = make(20_000, 0, ar=0.0, level_sd=0.05)
    det = KalmanLevel().fit(X, C)
    assert all(0.0005 < det.q[c] < 0.02 for c in COLS)                       # true q = 0.05² = 0.0025
    v = det.residuals(X, C)
    assert v["Tair"].std() < det.static.residuals(X, C)["Tair"].std()         # level removed
    Xh, Ch = make(20_000, 1, ar=0.0, level_sd=0.05)
    rate = (det.score(Xh, Ch) > det.threshold(0.01)).mean()
    assert 0.007 < rate < 0.015


def test_nan_and_gaps():
    X, C = make(2_000, 0)
    det = VARX(p=2).fit(X.drop(X.index[100:110]), C)                          # a gap during fitting is fine
    Xn = X.copy()
    Xn.iloc[500] = np.nan
    s = det.score(Xn, C)
    assert s.iloc[500:503].isna().all() and s.iloc[503:].notna().all()        # the row and the 2 rows that need it as a lag


def test_setpoint_subset():
    """``setpoints`` takes a column subset: True = all, () = none (= False), a tuple = only those columns."""
    from greenhouse_ad.detectors.residual_based import exog
    X, C = make(2000, 5)
    C["co2_vip"] = np.random.default_rng(1).normal(size=len(C))
    n_base = exog(C, False).shape[1]
    assert exog(C, True).shape[1] == n_base + len(SETPOINT_COLS)
    assert exog(C, ()).shape[1] == n_base
    assert list(exog(C, ("co2_vip",)).columns[n_base:]) == ["co2_vip"]
    full = StaticResidual(setpoints=True).fit(X, C)
    same = StaticResidual(setpoints=tuple(SETPOINT_COLS)).fit(X, C)
    np.testing.assert_allclose(full.score(X, C), same.score(X, C))
