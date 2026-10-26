import numpy as np
import pandas as pd

from greenhouse_ad.physics import (RISK_MIN_DURATION, RISK_RH, RISK_VPD, absolute_humidity, dew_point, humid_runs,
                                   humidity_deficit, risk_windows,
                                   saturation_vapour_pressure, vapour_pressure_deficit, vpd_risk_windows)


def test_reference_values():
    assert abs(saturation_vapour_pressure(20.0) - 2.338) < 0.002          # kPa, standard tables 2.339
    assert abs(absolute_humidity(20.0, 100.0) - 17.3) < 0.1                # g/m³
    assert abs(dew_point(20.0, 50.0) - 9.3) < 0.1                          # °C
    assert vapour_pressure_deficit(25.0, 100.0) == 0.0


def test_internal_consistency():
    t, rh = np.array([5.0, 18.0, 30.0]), np.array([40.0, 85.0, 99.0])
    np.testing.assert_allclose(saturation_vapour_pressure(dew_point(t, rh)), saturation_vapour_pressure(t) * rh / 100)
    np.testing.assert_allclose(dew_point(t, np.full(3, 100.0)), t)
    np.testing.assert_allclose(humidity_deficit(t, rh), absolute_humidity(t, 100.0) - absolute_humidity(t, rh))
    assert np.isnan(dew_point(20.0, 0.0))


def test_humid_runs_duration_and_missing():
    idx = pd.date_range("2020-01-01", periods=20, freq="5min", tz="UTC")
    c = pd.Series(False, index=idx)
    c.iloc[2:8] = True                     # 6 rows = 30 min
    c.iloc[10:13] = True                   # 3 rows = 15 min
    c.iloc[15:20] = True                   # row 17 missing below → runs of 2 + 2 rows
    c = c.astype("boolean")
    c.iloc[17] = pd.NA
    mask, runs = humid_runs(c, pd.Timedelta("30min"))
    assert len(runs) == 1 and runs.loc[0, "start"] == idx[2] and runs.loc[0, "duration"] == pd.Timedelta("30min")
    assert mask.sum() == 6 and not mask.iloc[10:20].any()


def test_risk_windows_d16():
    idx = pd.date_range("2020-01-01", periods=12 * 10, freq="5min", tz="UTC")
    rh = pd.Series(80.0, index=idx)
    rh.iloc[0:48] = 95.0                   # exactly 4 h
    rh.iloc[60:100] = 95.0                 # 3 h 20 min
    rh.iloc[70] = np.nan                   # flagged → breaks the second run further
    mask, runs = risk_windows(rh)
    assert len(runs) == 1 and mask.sum() == 48
    assert RISK_RH == 90.0 and RISK_MIN_DURATION == pd.Timedelta(hours=4)


def test_vpd_risk_windows_d24():
    idx = pd.date_range("2020-01-01", periods=12 * 10, freq="5min", tz="UTC")
    t = pd.Series(20.0, index=idx)
    rh = pd.Series(80.0, index=idx)
    rh.iloc[0:48] = 95.0                   # VPD = 0.12 kPa at 20 °C, exactly 4 h
    rh.iloc[60:110] = 91.0                 # RH > 90 % but VPD = 0.21 kPa ≥ 0.20: not a VPD window
    t.iloc[10] = np.nan                    # flagged Tair → breaks the first run
    mask, runs = vpd_risk_windows(t, rh)
    assert runs.empty and not mask.any()
    t.iloc[10] = 20.0
    mask, runs = vpd_risk_windows(t, rh)
    assert len(runs) == 1 and mask.sum() == 48
    assert RISK_VPD == 0.20
