import numpy as np
import pandas as pd
import pytest

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.univariate import UnivariateBands

rng = np.random.default_rng(0)
N = 60_000
X = pd.DataFrame(rng.normal(0, 1, (N, 3)), columns=["Tair", "logit_rh", "CO2air"])
C = pd.DataFrame({"regime": np.where(np.arange(N) % 2 == 0, "day", "night")})
X.loc[C["regime"] == "day", "Tair"] += 5                                    # regimes differ in level


@pytest.mark.parametrize("kind", ["gaussian", "quantile"])
def test_bonferroni_calibration_and_protocol(kind):
    train = pd.DataFrame(rng.normal(0, 1, (40_000, 3)), columns=X.columns)   # i.i.d. N(0, 1) train and held-out
    held = pd.DataFrame(rng.normal(0, 1, (40_000, 3)), columns=X.columns)
    det = UnivariateBands(kind).fit(train)
    assert isinstance(det, Detector)
    rate = (det.score(held) > det.threshold(0.01)).mean()
    assert 0.006 < rate < 0.014                                             # joint rate ≈ α (Bonferroni is near-exact for independent variables)


def test_explain_points_to_the_extreme_variable():
    det = UnivariateBands("quantile").fit(X)
    row = pd.DataFrame({"Tair": [2.5], "logit_rh": [9.0], "CO2air": [0.0]})
    e = det.explain(row)
    assert e.iloc[0].idxmax() == "logit_rh" and det.score(row).iloc[0] == e.iloc[0].max()
    assert e.iloc[0]["logit_rh"] == pytest.approx(-np.log10(2 / (N + 1)))    # beyond the training range → floor


def test_regime_bands_and_fallback():
    det = UnivariateBands("gaussian", by_regime=True).fit(X, C)
    row = pd.DataFrame({"Tair": [5.0, 5.0, 5.0], "logit_rh": [0.0] * 3, "CO2air": [0.0] * 3})
    ctx = pd.DataFrame({"regime": ["day", "night", None]})
    e = det.explain(row, ctx)["Tair"]
    assert e[0] < 1 and e[1] > 5                                            # normal by day, extreme at night
    glob = UnivariateBands("gaussian").fit(X).explain(row)["Tair"]
    assert e[2] == pytest.approx(glob[2])                                   # missing regime → global bands


def test_nan_rows_score_nan():
    det = UnivariateBands("gaussian").fit(X)
    row = pd.DataFrame({"Tair": [np.nan], "logit_rh": [np.nan], "CO2air": [np.nan]})
    assert det.score(row).isna().all()
