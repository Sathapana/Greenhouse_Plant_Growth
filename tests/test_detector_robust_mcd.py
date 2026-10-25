import numpy as np
import pandas as pd
import pytest
from scipy import stats

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.mahalanobis import Mahalanobis
from greenhouse_ad.detectors.robust_mcd import RobustMCD

rng = np.random.default_rng(0)
COLS = ["Tair", "logit_rh", "CO2air"]
COV = np.array([[4.0, -1.2, 0.6], [-1.2, 1.0, -0.3], [0.6, -0.3, 2.0]])
MEAN = np.array([20.0, 1.5, 600.0])


def draw(n):
    return pd.DataFrame(rng.multivariate_normal(MEAN, COV, n), columns=COLS)


@pytest.mark.parametrize("h", [0.75, None])
def test_consistent_and_calibrated_at_the_gaussian(h):
    det = RobustMCD(h).fit(draw(20_000))
    assert isinstance(det, Detector)
    np.testing.assert_allclose(det.cov, COV, rtol=0.06, atol=0.05)          # consistency factors applied
    rate = (det.score(draw(40_000)) > det.threshold(0.01)).mean()
    assert 0.007 < rate < 0.013
    assert det.threshold(0.01) == pytest.approx(stats.chi2.isf(0.01, 3))
    assert 0.95 < det.support_.mean() < 0.99                                  # reweighting keeps ≈ 97.5 %


def test_resists_contamination():
    clean = draw(18_000)
    shifted = pd.DataFrame(rng.multivariate_normal(MEAN + [6, 3, 0], COV, 2_000), columns=COLS)    # 10 % cluster across ρ(T, RH)
    X = pd.concat([clean, shifted], ignore_index=True)
    robust, classical = RobustMCD().fit(X), Mahalanobis().fit(X)
    assert np.linalg.det(classical.cov) > 1.5 * np.linalg.det(robust.cov)
    np.testing.assert_allclose(robust.mean, MEAN, atol=0.1)
    assert robust.support_.iloc[18_000:].mean() < 0.01                         # the cluster is down-weighted


def test_explain_matches_method_02_formulae():
    det = RobustMCD().fit(draw(5_000))
    x = pd.DataFrame([MEAN + [0.0, 0.0, 8.0]], columns=COLS)
    d = x.to_numpy() - det.mean
    rbc = (d @ det.prec) ** 2 / np.diag(det.prec)
    np.testing.assert_allclose(det.explain(x).to_numpy(), rbc)
    assert det.explain(x).iloc[0].idxmax() == "CO2air"
