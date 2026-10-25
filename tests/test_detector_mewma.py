import numpy as np
import pandas as pd
import pytest

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.mewma import MCUSUM, MEWMA, ewma, mcusum
from greenhouse_ad.detectors.regime_conditional import WEATHER_X
from greenhouse_ad.detectors.residual_based import StaticResidual
from greenhouse_ad.features import REGIMES, SETPOINT_COLS

COLS = ["Tair", "logit_rh", "CO2air"]
SD = np.array([0.5, 0.2, 20.0])


def make(n, seed, ar=0.0):
    """X = context effect + residual (i.i.d. or AR(1)), regular 5-min grid."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n, freq="5min", tz="UTC")
    C = pd.DataFrame({"regime": pd.Categorical(np.where(np.arange(n) % 288 < 144, "night", "day"), categories=list(REGIMES))},
                     index=idx)
    for w in WEATHER_X:
        C[w] = rng.normal(size=n)
    for s in SETPOINT_COLS:
        C[s] = 0.0
    e = rng.normal(size=(n, 3)) * SD
    for t in range(1, n):
        e[t] += ar * e[t - 1]
    X = e + [20.0, 1.5, 600.0]
    X[:, 0] += 2.0 * C["Iglob"].to_numpy()
    return pd.DataFrame(X, index=idx, columns=COLS), C


def test_ewma_recursion_and_gaps():
    A = np.array([[1.0], [np.nan], [1.0]])
    Z = ewma(A, 0.5)
    assert Z[0, 0] == 0.5 and np.isnan(Z[1, 0]) and Z[2, 0] == 0.75              # state kept over the gap


def test_mcusum_resets_below_k():
    W = np.array([[0.1, 0.0], [3.0, 4.0]])
    S = mcusum(W, 0.5)
    assert (S[0] == 0).all()                                                     # ‖w‖ = 0.1 ≤ k → reset
    np.testing.assert_allclose(S[1], np.array([3.0, 4.0]) * (1 - 0.5 / 5.0))


@pytest.mark.parametrize("make_det", [lambda: MEWMA(0.05), lambda: MEWMA(0.2), lambda: MCUSUM(0.5),
                                      lambda: MCUSUM(0.5, residual="varx"), lambda: MEWMA(0.05, residual="varx")])
def test_calibration_on_independent_residuals(make_det):
    X, C = make(40_000, 0)
    det = make_det().fit(X, C)
    assert isinstance(det, Detector)
    Xh, Ch = make(40_000, 1)
    rate = (det.score(Xh, Ch) > det.threshold(0.01)).mean()
    assert 0.006 < rate < 0.016                                                   # chart statistics are autocorrelated


def test_sigma_ratio_reflects_autocorrelation():
    X, C = make(30_000, 0)
    assert MEWMA(0.05).fit(X, C).sigma_ratio == pytest.approx(1.0, rel=0.15)        # i.i.d. → textbook Σ_Z
    Xa, Ca = make(30_000, 0, ar=0.9)
    assert MEWMA(0.05).fit(Xa, Ca).sigma_ratio > 5                                 # autocorrelated → much wider


def test_persistent_small_shift_is_seen_by_the_chart_not_the_static_residual():
    X, C = make(30_000, 0)
    m, s = MEWMA(0.05).fit(X, C), StaticResidual().fit(X, C)
    Xs = X.copy()
    Xs.iloc[20_000:20_300, 2] += 0.8 * SD[2]                                       # 0.8σ CO₂ offset for 25 h
    win = slice(Xs.index[20_100], Xs.index[20_299])
    assert (m.score(Xs, C)[win] > m.threshold(0.01)).mean() > 0.5
    assert (s.score(Xs, C)[win] > s.threshold(0.01)).mean() < 0.1
    assert m.explain(Xs, C).loc[win].mean().idxmax() == "CO2air"


def test_mcusum_statistic_is_whitened_norm():
    X, C = make(5_000, 0)
    det = MCUSUM(0.5).fit(X, C)
    R = det.base.residuals(X, C).to_numpy()
    S = mcusum(R @ det.inv_sqrt_e, 0.5)
    np.testing.assert_allclose(det.statistic(X, C).to_numpy(), (S ** 2).sum(axis=1), rtol=1e-9)


def test_validation_tail():
    X, C = make(20_000, 0)
    Xv, Cv = make(20_000, 2)
    det = MEWMA(0.05, tail="validation").fit(X, C).calibrate(Xv, Cv)
    rate = (det.score(Xv, Cv) > det.threshold(0.01)).mean()
    assert 0.008 < rate < 0.011                                                    # in-sample on the validation rows


def test_nan_rows():
    X, C = make(2_000, 0)
    det = MEWMA(0.05).fit(X, C)
    Xn = X.copy()
    Xn.iloc[500] = np.nan
    s = det.score(Xn, C)
    assert np.isnan(s.iloc[500]) and s.iloc[501:].notna().all()
