import numpy as np
import pandas as pd
import pytest
from scipy import stats

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.mahalanobis import Mahalanobis
from greenhouse_ad.detectors.pca_mspc import PCAMSPC

rng = np.random.default_rng(0)
COLS = ["Tair", "logit_rh", "CO2air"]
# strong 1-D structure: x = a·f + small noise (λ₁ dominant)
A = np.array([2.0, -0.8, 60.0])
NOISE = np.array([0.4, 0.3, 30.0])
MEAN = np.array([20.0, 1.5, 600.0])


def draw(n):
    f = rng.normal(size=(n, 1))
    return pd.DataFrame(MEAN + f * A + rng.normal(size=(n, 3)) * NOISE, columns=COLS)


@pytest.mark.parametrize("k", [1, 2])
def test_calibration_and_protocol(k):
    det = PCAMSPC(k).fit(draw(40_000))
    assert isinstance(det, Detector)
    s = det.stats(draw(40_000))
    for col, lim in [("T2", det.t2_limit(0.01)), ("SPE", det.spe_limit(0.01))]:
        assert 0.008 < (s[col] > lim).mean() < 0.012                      # each statistic calibrated on its own
    joint = (det.score(draw(40_000)) > det.threshold(0.01)).mean()
    assert 0.008 < joint < 0.012                                            # T², SPE independent at the Gaussian → ≈ α
    assert det.threshold(0.01) == pytest.approx(-np.log10(0.005))


def test_k2_spe_limit_exact_and_jm_close():
    det = PCAMSPC(2).fit(draw(20_000))
    assert det.h == pytest.approx(1.0)                                      # one residual component → λ₃·χ²₁
    assert det.spe_limit(0.01) == pytest.approx(det.lam[2] * stats.chi2.isf(0.01, 1))
    assert det.spe_limit_jm(0.01) == pytest.approx(det.spe_limit(0.01), rel=0.05)


def test_t2_plus_scaled_spe_is_d2_for_k2():
    X = draw(10_000)
    det, m = PCAMSPC(2).fit(X), Mahalanobis().fit(X)
    s = det.stats(X.iloc[:50])
    np.testing.assert_allclose(s["T2"] + s["SPE"] / det.lam[2], m.score(X.iloc[:50]), rtol=1e-6)


def test_press_picks_one_component_for_rank_one_structure():
    det = PCAMSPC().fit(draw(20_000)).calibrate(draw(5_000))
    assert det.k == 1 and list(det.press_.index) == [1, 2]


def test_break_goes_to_spe_and_extreme_to_t2():
    det = PCAMSPC(1).fit(draw(40_000))
    x = pd.DataFrame([MEAN + 4 * A, MEAN + [0.0, 0.0, 150.0]], columns=COLS)   # far along the structure; CO₂ off it
    s = det.stats(x)
    assert s["logp_T2"][0] > s["logp_SPE"][0] and s["logp_SPE"][1] > s["logp_T2"][1]
    e = det.explain(x)
    assert e.iloc[1].idxmax() == "CO2air"
    assert det.score(x).gt(det.threshold(0.01)).all()


def test_nan_rows_score_nan():
    det = PCAMSPC(1).fit(draw(1_000))
    row = pd.DataFrame({c: [np.nan] for c in COLS})
    assert det.score(row).isna().all()
