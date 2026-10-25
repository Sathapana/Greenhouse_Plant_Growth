import numpy as np
import pandas as pd
import pytest
from scipy import stats

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.regime_conditional import ContextRegression, GMMDetector, RegimeGaussian, WEATHER_X

rng = np.random.default_rng(0)
COLS = ["Tair", "logit_rh", "CO2air"]
COV = {"night": np.diag([1.0, 0.2, 400.0]), "day": np.array([[4.0, -1.0, 0.0], [-1.0, 0.6, 0.0], [0.0, 0.0, 900.0]])}
MEAN = {"night": np.array([18.0, 2.0, 600.0]), "day": np.array([25.0, 1.0, 800.0])}


def draw(n, t0="2020-01-01"):
    idx = pd.date_range(t0, periods=n, freq="5min", tz="UTC")
    reg = np.where(np.arange(n) % 3 == 0, "day", "night")
    X = np.empty((n, 3))
    for r in ("night", "day"):
        m = reg == r
        X[m] = rng.multivariate_normal(MEAN[r], COV[r], m.sum())
    C = pd.DataFrame({"regime": pd.Categorical(reg, categories=["night", "night+lamps", "day", "day+lamps"])}, index=idx)
    for w in WEATHER_X:
        C[w] = rng.normal(size=n)
    return pd.DataFrame(X, index=idx, columns=COLS), C


@pytest.mark.parametrize("tail", ["empirical", "F"])
def test_regime_gaussian_calibrated(tail):
    X, C = draw(30_000)
    det = RegimeGaussian(tail).fit(X, C)
    assert isinstance(det, Detector) and set(det.models) == {None, "night", "day"}        # rare regimes not fitted
    Xh, Ch = draw(30_000, "2021-01-01")
    rate = (det.score(Xh, Ch) > det.threshold(0.01)).mean()
    assert 0.008 < rate < 0.012


def test_regime_gaussian_uses_the_rows_regime_and_falls_back():
    X, C = draw(30_000)
    det = RegimeGaussian().fit(X, C)
    x = pd.DataFrame([MEAN["day"]] * 3, columns=COLS, index=X.index[:3])
    c = C.iloc[:3].copy()
    c["regime"] = pd.Categorical(["day", "night", None], categories=c["regime"].cat.categories)
    s = det.statistic(x, c)
    assert s.iloc[0] < 0.1 and s.iloc[1] > 50                                              # normal by day, extreme at night
    glob = det.models[None]
    assert s.iloc[2] == pytest.approx(float((MEAN["day"] - glob[0]) @ glob[2] @ (MEAN["day"] - glob[0])))
    e = det.explain(x, c)
    assert e.shape == (3, 3) and e.iloc[1].idxmax() == "CO2air"                         # day CO₂ at night: 10σ (Tair 7σ)


def test_empirical_tail_floor_and_threshold():
    X, C = draw(10_000)
    det = RegimeGaussian().fit(X, C)
    far = pd.DataFrame([MEAN["night"] + [50, 0, 0]], columns=COLS, index=X.index[:1])
    n_night = det._n["night"]
    assert det.score(far, C.iloc[:1].assign(regime=pd.Categorical(["night"], categories=C["regime"].cat.categories))).iloc[0] \
        == pytest.approx(-np.log10(1 / (n_night + 1)))
    assert det.threshold(0.001) == pytest.approx(3.0)


def test_context_regression_removes_context_effect():
    X, C = draw(30_000)
    X["Tair"] += 3 * C["Iglob"]                                                              # weather drives Tair
    det = ContextRegression().fit(X, C)
    E = det.residuals(X, C)
    assert abs(np.corrcoef(E["Tair"], C["Iglob"])[0, 1]) < 0.01
    Xh, Ch = draw(30_000, "2021-01-01")
    Xh["Tair"] += 3 * Ch["Iglob"]
    rate = (det.score(Xh, Ch) > det.threshold(0.01)).mean()
    assert 0.007 < rate < 0.016                                                              # mixture residuals: not Gaussian


def test_gmm_bic_and_calibration():
    X, C = draw(20_000)
    det = GMMDetector(max_components=4, n_init=1).fit(X)
    assert det.k >= 2                                                                         # two regimes in the data
    Xh, _ = draw(20_000, "2021-01-01")
    rate = (det.score(Xh) > det.threshold(0.01)).mean()
    assert 0.007 < rate < 0.013
    x = pd.DataFrame([MEAN["night"] + [0, 0, -200]], columns=COLS, index=X.index[:1])   # night component stays responsible
    assert det.explain(x).iloc[0].idxmax() == "CO2air"


def test_nan_rows():
    X, C = draw(2_000)
    row = pd.DataFrame({c: [np.nan] for c in COLS}, index=X.index[:1])
    for det in (RegimeGaussian().fit(X, C), ContextRegression().fit(X, C), GMMDetector(2, 1).fit(X)):
        assert det.score(row, C.iloc[:1]).isna().all()
