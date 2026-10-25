import numpy as np
import pandas as pd
import pytest

from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.injection import MIN_GAP, copy_seed, inject
from greenhouse_ad.metrics import alarm_runs, attribution, event_detection, false_alarms_per_day, pr_auc

DAYS = 30
IDX = pd.date_range("2020-02-01", periods=288 * DAYS, freq="5min", tz="UTC")


def _data():
    rng = np.random.default_rng(1)
    h = IDX.hour.to_numpy() + IDX.minute.to_numpy() / 60
    day = np.repeat(rng.normal(0, 1, (DAYS, 3)), 288, axis=0)              # day-to-day level changes (EDA 04)
    X = pd.DataFrame({"Tair": 20 + 3 * np.sin(2 * np.pi * h / 24) + 3 * day[:, 0] + rng.normal(0, 0.3, len(IDX)),
                      "logit_rh": 1.5 + 0.5 * np.cos(2 * np.pi * h / 24) + 0.5 * day[:, 1] + rng.normal(0, 0.1, len(IDX)),
                      "CO2air": 600 + 100 * np.sin(2 * np.pi * h / 24) + 100 * day[:, 2] + rng.normal(0, 20, len(IDX))}, index=IDX)
    night = (h < 6) | (h >= 20)
    lamps = (IDX.day.to_numpy() % 2 == 0) & night                     # lamps on during alternate nights
    regime = pd.Series(np.select([night & ~lamps, night & lamps], ["night", "night+lamps"], "day"), index=IDX)
    eligible = pd.Series((IDX >= IDX[0] + pd.Timedelta(days=10)) & (IDX < IDX[0] + pd.Timedelta(days=25)), index=IDX)
    return X, regime, eligible, X.std()


def _check_common(inj, X, eligible):
    assert len(inj.truth) > 0
    assert eligible[inj.labels].all()                                  # only eligible rows changed / labelled
    changed = (inj.X != X).any(axis=1)
    assert not changed[~inj.labels].any()
    starts, ends = inj.truth["start"].to_numpy(), inj.truth["end"].to_numpy()
    assert (starts[1:] - ends[:-1] >= MIN_GAP).all()                   # spacing


@pytest.mark.parametrize("kind, magnitude", [("I1", 4), ("I2", 1), ("I3", 3), ("I4", 2), ("I5", 1)])
def test_injection_types(kind, magnitude):
    X, regime, eligible, sigma = _data()
    inj = inject(X, eligible, kind, magnitude, sigma, seed=copy_seed(0, kind, magnitude), regime=regime)
    _check_common(inj, X, eligible)
    for ev in inj.truth.itertuples():
        w = slice(ev.start, ev.end)
        diff = inj.X.loc[w] - X.loc[w]
        if kind == "I5":
            assert ev.variables == "Tair,logit_rh,CO2air" and ev.target_regime in ("night", "night+lamps")
            src = X.shift(-288 * ev.donor_shift_days).loc[w]
            np.testing.assert_allclose(inj.X.loc[w], src)
            assert (regime.shift(-288 * ev.donor_shift_days).loc[w] != ev.target_regime).all()
            continue
        others = [c for c in X.columns if c != ev.variables]
        assert (diff[others] == 0).all().all()                         # single variable
        d = diff[ev.variables].to_numpy()
        if kind == "I1":
            np.testing.assert_allclose(np.abs(d), magnitude * sigma[ev.variables])
            assert 1 <= len(d) <= 3
        elif kind == "I3":
            assert inj.X.loc[w, ev.variables].nunique() == 1
        elif kind == "I4":
            assert abs(abs(d[-1]) - magnitude * sigma[ev.variables]) < 1e-9 and np.all(np.diff(np.abs(d)) > 0)
        elif kind == "I2":
            src = X[ev.variables].shift(-288 * ev.donor_shift_days).loc[w]
            np.testing.assert_allclose(inj.X.loc[w, ev.variables], src)  # values copied from a real day
            assert ev.size >= magnitude and ev.end - ev.start == pd.Timedelta("3h") - pd.Timedelta("5min")


def test_injection_is_deterministic():
    X, regime, eligible, sigma = _data()
    a = inject(X, eligible, "I2", 1, sigma, seed=copy_seed(2, "I2", 1), regime=regime)
    b = inject(X, eligible, "I2", 1, sigma, seed=copy_seed(2, "I2", 1), regime=regime)
    pd.testing.assert_frame_equal(a.truth, b.truth)
    c = inject(X, eligible, "I2", 1, sigma, seed=copy_seed(3, "I2", 1), regime=regime)
    assert not a.truth["start"].equals(c.truth["start"])


def test_detection_metrics():
    idx = pd.date_range("2020-01-01", periods=288, freq="5min", tz="UTC")
    alarms = pd.Series(False, index=idx)
    alarms.iloc[[10, 11, 12, 100, 200]] = True
    assert len(alarm_runs(alarms)) == 3 and false_alarms_per_day(alarms) == 3.0
    truth = pd.DataFrame({"event": [0, 1, 2], "start": idx[[8, 90, 150]], "end": idx[[9, 95, 160]],
                          "variables": ["Tair", "CO2air", "Tair,logit_rh,CO2air"]})
    det = event_detection(alarms, truth)                               # tolerance 1 h = 12 steps
    assert det["detected"].tolist() == [True, True, False]
    assert det.loc[0, "delay"] == pd.Timedelta("10min")
    none = event_detection(pd.Series(False, index=idx), truth)              # no alarm at all: tz-aware NaT, no error
    assert not none["detected"].any() and none["delay"].isna().all()
    contrib = pd.DataFrame({"Tair": 1.0, "logit_rh": 0.0, "CO2air": 0.0}, index=idx)
    att = attribution(contrib, det)
    assert att["correct"].tolist() == [True, False]
    labels = pd.Series(False, index=idx); labels.iloc[10:13] = True
    assert pr_auc(labels.astype(float), labels) == 1.0


def test_detector_protocol_is_checkable():
    class Dummy:
        def fit(self, X, context=None): return self
        def score(self, X, context=None): return X.iloc[:, 0]
        def threshold(self, alpha): return 0.0
        def explain(self, X, context=None): return X
    assert isinstance(Dummy(), Detector)
