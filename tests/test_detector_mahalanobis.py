import numpy as np
import pandas as pd
import pytest
from scipy import stats

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.mahalanobis import Mahalanobis

rng = np.random.default_rng(0)
COLS = ["Tair", "logit_rh", "CO2air"]
COV = np.array([[4.0, -1.2, 0.6], [-1.2, 1.0, -0.3], [0.6, -0.3, 2.0]])
MEAN = np.array([20.0, 1.5, 600.0])


def draw(n):
    return pd.DataFrame(rng.multivariate_normal(MEAN, COV, n), columns=COLS)


def test_calibration_and_protocol():
    det = Mahalanobis().fit(draw(40_000))
    assert isinstance(det, Detector)
    rate = (det.score(draw(40_000)) > det.threshold(0.01)).mean()
    assert 0.008 < rate < 0.012
    assert det.threshold(0.01) == pytest.approx(stats.chi2.isf(0.01, 3), rel=1e-3)   # large n → χ²₃


def test_f_threshold_small_n():
    n = 20
    det = Mahalanobis().fit(draw(n))
    expected = 3 * (n + 1) * (n - 1) / (n * (n - 3)) * stats.f.isf(0.05, 3, n - 3)
    assert det.threshold(0.05) == pytest.approx(expected)


def test_validation_threshold():
    det = Mahalanobis(threshold="validation").fit(draw(20_000)).calibrate(draw(20_000))
    assert det.threshold(0.01) == pytest.approx(stats.chi2.isf(0.01, 3), rel=0.1)


def test_contributions():
    train = draw(40_000)
    x = pd.DataFrame([MEAN + [0.0, 0.0, 0.0], MEAN + [0.0, 0.0, 8.0]], columns=COLS)   # mean; CO₂ spike of 5.7σ
    s = Mahalanobis().fit(train).score(x)
    for kind in ("whitened", "partial"):
        e = Mahalanobis(contribution=kind).fit(train).explain(x)
        np.testing.assert_allclose(e.sum(axis=1), s, rtol=1e-9)                        # these two sum to D²
    rbc = Mahalanobis().fit(train).explain(x)
    assert rbc.iloc[1].idxmax() == "CO2air" and (rbc.to_numpy() >= 0).all()
    assert rbc.iloc[0].max() == pytest.approx(0.0, abs=1e-3)


def test_rbc_null_distribution_is_chi2_1():
    det = Mahalanobis().fit(draw(40_000))
    e = det.explain(draw(40_000))
    assert ((e > stats.chi2.isf(0.01, 1)).mean() - 0.01).abs().max() < 0.003


def test_correlation_break_in_band():
    """In-band values that break the T–RH correlation: high D², each marginal unremarkable (the H1 contrast)."""
    det = Mahalanobis().fit(draw(40_000))
    x = pd.DataFrame([MEAN + [3.6, 1.8, 0.0]], columns=COLS)    # +1.8σ Tair and +1.8σ logit RH, but ρ = −0.6
    z = (x - MEAN) / np.sqrt(np.diag(COV))
    assert (z.abs() < 2).all(axis=None) and det.score(x).iloc[0] > det.threshold(0.01)


def test_nan_rows_score_nan():
    det = Mahalanobis().fit(draw(1_000))
    row = pd.DataFrame({c: [np.nan] for c in COLS})
    assert det.score(row).isna().all() and det.explain(row).isna().all(axis=None)
