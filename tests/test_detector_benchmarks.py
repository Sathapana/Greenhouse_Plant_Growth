import numpy as np
import pandas as pd
import pytest

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.detectors.benchmarks import LOF, Autoencoder, IsolationForest
from greenhouse_ad.detectors.regime_conditional import WEATHER_X
from greenhouse_ad.features import REGIMES, SETPOINT_COLS

COLS = ["Tair", "logit_rh", "CO2air"]
SD = np.array([0.5, 0.2, 20.0])


def make(n, seed):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n, freq="5min", tz="UTC")
    C = pd.DataFrame({"regime": pd.Categorical(np.where(np.arange(n) % 288 < 144, "night", "day"), categories=list(REGIMES))},
                     index=idx)
    for w in WEATHER_X:
        C[w] = rng.normal(size=n)
    for s in SETPOINT_COLS:
        C[s] = 0.0
    X = rng.normal(size=(n, 3)) * SD + [20.0, 1.5, 600.0]
    X[:, 0] += 2.0 * C["Iglob"].to_numpy()                                   # Tair follows the weather
    return pd.DataFrame(X, index=idx, columns=COLS), C


MAKERS = [lambda: IsolationForest(), lambda: IsolationForest(context=False), lambda: LOF(), lambda: Autoencoder()]


@pytest.mark.parametrize("make_det", MAKERS)
def test_validation_tail_is_calibrated(make_det):
    X, C = make(12_000, 0)
    Xv, Cv = make(12_000, 1)
    Xh, Ch = make(12_000, 2)
    det = make_det().fit(X, C).calibrate(Xv, Cv)
    assert isinstance(det, Detector)
    rate = (det.score(Xh, Ch) > det.threshold(0.01)).mean()
    assert 0.005 < rate < 0.02


@pytest.mark.parametrize("make_det", MAKERS)
def test_extreme_value_is_flagged_and_explained(make_det):
    X, C = make(12_000, 0)
    det = make_det().fit(X, C).calibrate(*make(6_000, 1))
    x = X.iloc[[100]].copy()
    x["CO2air"] += 10 * SD[2]                                                  # 10σ CO₂ excursion
    s = det.score(x, C).iloc[0]
    if isinstance(det, IsolationForest):                                      # saturates beyond the training range: ranks
        assert s > det.score(X.iloc[:2000], C).median()                       # high, but need not cross the 1 % threshold
    else:
        assert s > det.threshold(0.01)
    assert det.explain(x, C).iloc[0].idxmax() == "CO2air"


def test_training_tail_and_lof_holdout():
    X, C = make(15_000, 0)
    det = LOF(tail="training").fit(X, C)
    assert len(det._sorted) == 15_000 - 10_000                                  # only rows not used for fitting
    Xh, Ch = make(12_000, 2)
    assert 0.004 < (det.score(Xh, Ch) > det.threshold(0.01)).mean() < 0.02


def test_nan_rows():
    X, C = make(3_000, 0)
    det = IsolationForest().fit(X, C)
    row = pd.DataFrame({c: [np.nan] for c in COLS}, index=X.index[:1])
    assert det.score(row, C).isna().all() and det.explain(row, C).isna().all(axis=None)


def test_benchmark_setpoint_selection():
    from greenhouse_ad.detectors.benchmarks import Autoencoder
    from greenhouse_ad.features import SETPOINT_COLS
    keep = tuple(SETPOINT_COLS[:3])
    assert Autoencoder(setpoints=keep).setpoints == keep and Autoencoder().setpoints is True
