import numpy as np
import pandas as pd
import pytest

from greenhouse_ad.splits import ORIGIN
from greenhouse_ad.walkforward import WalkForward, block_start, quasi_constant

IDX = pd.date_range(ORIGIN, periods=288 * 7 * 10, freq="5min")          # 10 weekly blocks from the split origin


class Mean:
    """Records what it was fitted on; score = X.Tair − training mean, threshold 2."""
    def __init__(self, setpoints=()):
        self.setpoints = setpoints
    def fit(self, X, context=None):
        self.mu, self.fit_to, self.fit_from, self.n = X["Tair"].mean(), X.index.max(), X.index.min(), len(X)
        return self
    def score(self, X, context=None):
        return (X["Tair"] - self.mu).rename("score")
    def threshold(self, alpha):
        return 2.0
    def explain(self, X, context=None):
        return X[["Tair"]] - self.mu


def _xc():
    X = pd.DataFrame({"Tair": np.arange(len(IDX), dtype=float) / 1000.0}, index=IDX)
    C = pd.DataFrame({"a": 1.0, "b": np.arange(len(IDX)) % 7}, index=IDX)
    C.iloc[:5, 0] = 2.0                                                   # 'a' quasi-constant (> 99 % one value)
    return X, C


def test_week_models_see_only_the_past_window():
    X, C = _xc()
    wf = WalkForward(Mean, window_weeks=4, setpoints=("a", "b")).fit(X, C)
    assert list(wf.models) == list(range(4, 10))
    for b, det in wf.models.items():
        start = block_start(b)
        assert det.fit_to < start and det.fit_from >= start - pd.Timedelta(weeks=4)
    expanding = WalkForward(Mean, window_weeks=None, setpoints=()).fit(X, C)
    assert all(d.fit_from == IDX[0] for d in expanding.models.values())


def test_score_ratio_threshold_and_no_score_before_first_block():
    X, C = _xc()
    wf = WalkForward(Mean, window_weeks=2, setpoints=()).fit(X, C)
    s = wf.score(X, C)
    assert s[s.index < block_start(4)].isna().all() and s[s.index >= block_start(4)].notna().all()
    b = 6
    row = block_start(b) + pd.Timedelta("1h")
    assert s[row] == pytest.approx((X.loc[row, "Tair"] - wf.models[b].mu) / 2.0)
    assert wf.threshold(0.01) == 1.0
    with pytest.raises(ValueError):
        wf.threshold(0.001)
    e = wf.explain(X, C)
    assert e.loc[row, "Tair"] == pytest.approx(X.loc[row, "Tair"] - wf.models[b].mu)


def test_quasi_constant_set_points_are_dropped():
    X, C = _xc()
    assert quasi_constant(C, ["a", "b"]) == ("a",)
    wf = WalkForward(Mean, window_weeks=4, setpoints=("a", "b")).fit(X, C)
    assert all(m.setpoints == ("b",) for m in wf.models.values())
    assert all(d == ("a",) for d in wf.info["dropped_setpoints"])


def test_out_of_sample_threshold_uses_past_weeks_only():
    from greenhouse_ad.splits import block_number
    from greenhouse_ad.walkforward import OutOfSampleThreshold
    X, C = _xc()
    wf = WalkForward(Mean, window_weeks=2, setpoints=()).fit(X, C)
    clean = pd.Series(True, index=IDX)
    oos = OutOfSampleThreshold(wf, weeks=4, min_weeks=2).calibrate_out_of_sample(X, C, clean)
    assert list(oos.thresholds) == list(range(6, 10))                    # blocks 4, 5 lack two previous scored weeks
    stat = oos.statistic(X, C)
    blk = block_number(IDX)
    b = 8
    past = stat[(blk >= b - 4) & (blk < b)].dropna()                     # blocks 4–7 (all scored), each by its own model
    assert oos.thresholds[b] == pytest.approx(np.quantile(past, 0.99))
    s = oos.score(X, C)
    assert s[s.index < block_start(6)].isna().all()
    row = block_start(b) + pd.Timedelta("2h")
    assert s[row] == pytest.approx(stat[row] / oos.thresholds[b])
    assert oos.threshold(0.01) == 1.0
    assert oos.explain(X, C).loc[block_start(5) + pd.Timedelta("1h")].isna().all()
