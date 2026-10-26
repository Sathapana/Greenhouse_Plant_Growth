import numpy as np
import pandas as pd

from greenhouse_ad.features import (ACTUATOR_COLS, LIGHT_COLS, SETPOINT_COLS, WEATHER_COLS, X_COLS, context,
                                    diurnal, fit_mask, logit_rh, monitored, regime)
from greenhouse_ad.metrics import block_bootstrap_ci, interior_detection, rate_with_ci
from greenhouse_ad.splits import ORIGIN


def test_logit_rh_values_and_bounds():
    out = logit_rh(np.array([50.0, 100.0, np.nan]))
    assert out[0] == 0.0
    assert np.isfinite(out[1]) and out[1] > 9                                        # saturated air stays finite
    assert np.isnan(out[2])
    s = logit_rh(pd.Series([60.0, 80.0], index=[3, 4]))
    assert list(s.index) == [3, 4] and s.is_monotonic_increasing


def test_monitored_and_fit_mask():
    idx = pd.DatetimeIndex(["2019-12-20 12:00", "2020-01-05 12:00", "2020-01-05 12:05", "2020-01-05 12:10"], tz="UTC")
    df = pd.DataFrame({"Tair": [20.0, 20.0, 21.0, np.nan], "Rhair": [80.0, 80.0, 85.0, 90.0], "CO2air": [500.0, 500.0, 600.0, 700.0],
                       "qc_Tair": [False, False, False, True], "qc_Rhair": [False, False, True, False],
                       "qc_CO2air": [False, False, False, False]}, index=idx)
    assert tuple(monitored(df).columns) == X_COLS
    assert fit_mask(df).tolist() == [False, True, False, False]                     # row 0: start-up week (D18)
    assert fit_mask(df, exclude_start_up=False).tolist() == [True, True, False, False]


def test_bootstrap_degenerate_and_reproducible():
    groups = np.repeat(np.arange(20), 10)
    assert block_bootstrap_ci(np.zeros(200), groups) == (0.0, 0.0)
    hits = np.random.default_rng(1).random(200) < 0.1
    assert block_bootstrap_ci(hits, groups) == block_bootstrap_ci(hits, groups)


def test_clustered_hits_give_wider_interval_than_scattered():
    # same rate (5 %), but all hits in one of 20 groups vs spread evenly
    groups = np.repeat(np.arange(20), 100)
    clustered = groups == 0
    scattered = np.arange(2000) % 20 == 0
    lo_c, hi_c = block_bootstrap_ci(clustered, groups)
    lo_s, hi_s = block_bootstrap_ci(scattered, groups)
    assert hi_s - lo_s < 1e-12 and hi_c - lo_c > 0.05


def test_rate_with_ci_contains_rate():
    idx = pd.date_range(ORIGIN, periods=288 * 28, freq="5min")
    hits = pd.Series(np.random.default_rng(2).random(len(idx)) < 0.02, index=idx)
    r = rate_with_ci(hits)
    assert r["n"] == len(idx)
    assert r["day_lo"] <= r["rate"] <= r["day_hi"] and r["week_lo"] <= r["rate"] <= r["week_hi"]


def test_regime_mapping_and_missing():
    sun = pd.Series([False, False, True, True, pd.NA, True], dtype="boolean")
    lamps = pd.Series([False, True, False, True, True, pd.NA], dtype="boolean")
    r = regime(sun, lamps)
    assert r.iloc[:4].tolist() == ["night", "night+lamps", "day", "day+lamps"]
    assert r.iloc[4:].isna().all()


def test_context_columns_and_alignment():
    idx = pd.date_range(ORIGIN, periods=4, freq="5min")
    cols = ACTUATOR_COLS + LIGHT_COLS + SETPOINT_COLS
    df = pd.DataFrame(1.0, index=idx, columns=list(cols))
    df["AssimLight"] = [0.0, 100.0, np.nan, 0.0]
    wx = pd.DataFrame(5.0, index=idx[::-1], columns=list(WEATHER_COLS))              # reversed order on purpose
    wx.loc[idx[3], "Iglob"] = 200.0
    c = context(df, wx)
    assert c.index.equals(idx)
    assert c["regime"].astype("string").tolist()[:2] == ["night", "night+lamps"]
    assert pd.isna(c["regime"].iloc[2]) and c["regime"].iloc[3] == "day"
    assert c["clock_hour"].iloc[0] == 0.0                                              # 23:00 UTC = midnight CET
    assert set(cols + WEATHER_COLS) <= set(c.columns)


def test_diurnal_harmonics():
    idx = pd.date_range("2020-03-29 00:00", periods=288 * 2, freq="5min", tz="UTC")     # spans the DST date: UTC is unaffected
    h = diurnal(idx)
    assert list(h.columns) == ["sin1", "cos1", "sin2", "cos2"] and h.index.equals(idx)
    np.testing.assert_allclose(h.iloc[0].to_numpy(), [0, 1, 0, 1], atol=1e-12)              # midnight UTC
    np.testing.assert_allclose(h.loc["2020-03-29 06:00", ["sin1", "cos1"]].to_numpy(), [1, 0], atol=1e-12)
    np.testing.assert_allclose(h.iloc[:288].to_numpy(), h.iloc[288:].to_numpy(), atol=1e-12)  # 24-h periodic
    assert list(diurnal(idx, harmonics=1).columns) == ["sin1", "cos1"]


def test_interior_detection_ignores_event_edges():
    idx = pd.date_range("2020-02-01", periods=200, freq="5min", tz="UTC")
    truth = pd.DataFrame({"start": [idx[10], idx[50], idx[100]], "end": [idx[30], idx[52], idx[130]]})
    a = pd.Series(False, index=idx)
    a[idx[10]] = True                                          # onset alarm only (event 0)
    a[idx[110]] = True                                         # interior alarm (event 2)
    r = interior_detection(a, truth)
    assert r.tolist()[0] is False and r.isna().iloc[1] and r.tolist()[2] is True   # event 1 (10 min) has no interior


def test_exogenous_setpoints_d25():
    from greenhouse_ad.features import FEEDBACK_SETPOINTS, exogenous_setpoints
    from greenhouse_ad.io import COMPARTMENTS
    assert exogenous_setpoints("Reference") == SETPOINT_COLS
    assert "window_pos_lee_vip" not in exogenous_setpoints("Automatoes") and "co2_vip" in exogenous_setpoints("Automatoes")
    assert "co2_vip" not in exogenous_setpoints("Digilog") and len(exogenous_setpoints("Digilog")) == len(SETPOINT_COLS) - 1
    assert set(FEEDBACK_SETPOINTS) <= set(COMPARTMENTS)
