import numpy as np
import pandas as pd

from greenhouse_ad.evaluate import CompartmentData, evaluate

IDX = pd.date_range("2020-02-01", periods=288 * 20, freq="5min", tz="UTC")


def _data():
    rng = np.random.default_rng(0)
    day = np.repeat(rng.normal(0, 1, (20, 3)), 288, axis=0)
    X = pd.DataFrame(rng.normal(0, 1, (len(IDX), 3)) + day, index=IDX, columns=["Tair", "logit_rh", "CO2air"])
    h = IDX.hour.to_numpy()
    regime = np.where((h < 6) | (h >= 20), np.where(IDX.day.to_numpy() % 2 == 0, "night+lamps", "night"), "day")
    C = pd.DataFrame({"regime": pd.Categorical(regime)}, index=IDX)
    days = (IDX - IDX[0]) // pd.Timedelta("1D")
    train = pd.Series(np.asarray(days < 10), index=IDX)
    val = pd.Series(np.asarray((days >= 10) & (days < 14)), index=IDX)
    test = pd.Series(np.asarray(days >= 15), index=IDX)
    fault = pd.Series(False, index=IDX); fault.iloc[100:103] = True
    return CompartmentData("Reference", X, C, train, val, test, pd.Series(True, index=IDX), fault)


class Constant:
    def __init__(self, value):
        self.value = value
    def fit(self, X, context=None): return self
    def score(self, X, context=None): return pd.Series(self.value, index=X.index)
    def threshold(self, alpha): return 0.5
    def explain(self, X, context=None): return pd.DataFrame(self.value, index=X.index, columns=X.columns)


def test_harness_with_trivial_detectors():
    data = _data()
    never = evaluate(lambda: Constant(0.0), data, kinds=("I1", "I3"))
    always = evaluate(lambda: Constant(1.0), data, kinds=("I1", "I3"))
    assert (never["calibration"]["rate"] == 0).all() and (always["calibration"]["rate"] == 1).all()
    assert set(never["calibration"]["subset"]) == {"val", "val w/o wind-down", "test"}
    inj = never["injection"]
    assert set(inj["kind"]) == {"I1", "I3"} and (inj["events"] > 0).all()
    assert (inj["recall"] == 0).all() and (always["injection"]["recall"] == 1).all()
    assert (always["injection"]["null recall"] == 1).all()                    # null control sees the same alarms
    assert never["real_faults"]["detected"].tolist() == [False]
    assert always["real_faults"]["detected"].tolist() == [True]
    ev = always["events"]
    assert {"detected", "null_detected", "outside_99_band", "compartment", "interior_detected", "interior_null"} <= set(ev.columns)
    i3 = always["injection"].set_index("kind").loc["I3"]
    assert (i3["interior recall"] == 1).all() and (i3["interior null"] == 1).all()   # long I3 windows have an interior
    assert never["injection"]["interior recall"].fillna(0).eq(0).all()


class Mean:
    """Score = |x_Tair − training mean|; threshold 2."""
    def fit(self, X, context=None):
        self.mu = X["Tair"].mean()
        return self
    def score(self, X, context=None): return (X["Tair"] - self.mu).abs()
    def threshold(self, alpha): return 2.0
    def explain(self, X, context=None): return pd.DataFrame(0.0, index=X.index, columns=X.columns)


def test_fitted_detector_is_used_as_is():
    data = _data()
    own = evaluate(Mean, data, kinds=("I1",))
    det = Mean().fit(data.X[data.train])
    same = evaluate(None, data, kinds=("I1",), fitted=det)
    pd.testing.assert_frame_equal(own["calibration"], same["calibration"])
    det.mu += 10                                          # "another compartment": every row alarms
    moved = evaluate(None, data, kinds=("I1",), fitted=det)
    assert (moved["calibration"]["rate"] == 1).all()


def test_load_rejects_unknown_split():
    import pytest
    from greenhouse_ad.evaluate import load
    with pytest.raises(ValueError):
        load("Reference", wx=pd.DataFrame(), split="random")
