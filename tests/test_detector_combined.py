import numpy as np
import pandas as pd
import pytest

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.combined import Combined
from greenhouse_ad.detectors.mahalanobis import Mahalanobis

COLS = ["Tair", "logit_rh", "CO2air"]
IDX = pd.date_range("2020-01-01", periods=4, freq="5min", tz="UTC")


class Fixed:
    """Scores −log10 p from a fixed column; explain puts the score on one variable."""
    def __init__(self, values, var):
        self.values, self.var = np.asarray(values, float), var
    def fit(self, X, context=None): return self
    def score(self, X, context=None): return pd.Series(self.values, index=X.index)
    def threshold(self, alpha): return float(-np.log10(alpha))
    def explain(self, X, context=None):
        out = pd.DataFrame(0.0, index=X.index, columns=X.columns)
        out[self.var] = self.values
        return out


X = pd.DataFrame(0.0, index=IDX, columns=COLS)


def test_max_score_bonferroni_threshold_and_explain():
    det = Combined([Fixed([1.0, 3.0, np.nan, np.nan], "Tair"), Fixed([2.5, 0.5, 4.0, np.nan], "CO2air")]).fit(X)
    assert isinstance(det, Detector)
    s = det.score(X)
    assert s.tolist()[:3] == [2.5, 3.0, 4.0] and np.isnan(s.iloc[3])            # NaN component ignored unless all NaN
    assert det.threshold(0.01) == pytest.approx(-np.log10(0.005))
    e = det.explain(X)
    assert e.iloc[0].idxmax() == "CO2air" and e.iloc[1].idxmax() == "Tair" and e.iloc[2].idxmax() == "CO2air"
    assert e.iloc[3].isna().all()


def test_rejects_components_on_another_scale():
    with pytest.raises(ValueError):
        Combined([Fixed([0.0] * 4, "Tair"), Mahalanobis()]).fit(
            pd.DataFrame(np.random.default_rng(0).normal(size=(50, 3)), columns=COLS))


def test_calibrate_is_forwarded():
    class Cal(Fixed):
        called = False
        def calibrate(self, X, context=None):
            Cal.called = True
            return self
    Combined([Cal([0.0] * 4, "Tair"), Fixed([0.0] * 4, "CO2air")]).fit(X).calibrate(X)
    assert Cal.called
