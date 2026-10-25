import numpy as np
import pandas as pd

from greenhouse_ad.clean import controller_time, humidity_deficit, qc_reasons, to_utc


def _frame(n=40, start="2020-01-10 00:00", **overrides):
    idx = pd.date_range(start, periods=n, freq="5min")
    df = pd.DataFrame({
        "Tair": 20.0, "Rhair": 80.0, "CO2air": 600.0,
        "AssimLight": 0.0, "Tot_PAR_Lamps": 0.0,
        "int_blue_vip": 0.0, "int_red_vip": 0.0, "int_farred_vip": 0.0, "int_white_vip": 0.0,
    }, index=idx)
    hd = overrides.pop("HumDef", {})
    for col, values in overrides.items():
        for i, v in values.items():
            df.iloc[i, df.columns.get_loc(col)] = v
    return _consistent(df, hd)


def _consistent(df, humdef_overrides=None):
    """Set HumDef as the process computer does (from Tair, Rhair), then apply explicit overrides."""
    df["HumDef"] = humidity_deficit(df["Tair"], df["Rhair"])
    for i, v in (humdef_overrides or {}).items():
        df.iloc[i, df.columns.get_loc("HumDef")] = v
    return df


def test_to_utc_offsets_and_hidden_hour():
    idx = pd.date_range("2020-03-30 06:00", "2020-03-30 08:15", freq="5min")
    df = pd.DataFrame({"x": np.arange(len(idx), dtype=float)}, index=idx)
    out = to_utc(df)
    assert out.index.tz is not None
    assert out.loc[pd.Timestamp("2020-03-30 05:00", tz="UTC"), "x"] == 0          # 06:00 CET
    assert out.loc[pd.Timestamp("2020-03-30 05:50", tz="UTC"), "x"] == 22          # 07:50 CEST
    # only 4 real steps (05:30-05:45 UTC) are missing, not 16
    assert out["x"].isna().sum() == 4
    assert (out.index.to_series().diff().dropna() == pd.Timedelta("5min")).all()


def test_spike_and_return_is_glitch_but_step_is_not():
    spike = qc_reasons(_frame(Tair={10: 8.0}))
    assert spike["Tair"].iloc[10] == "glitch"
    step = _frame()
    step.iloc[20:, step.columns.get_loc("Tair")] = 12.0                           # sustained 8 °C drop
    assert qc_reasons(_consistent(step))["Tair"].isna().all()


def test_halo_spreads_to_neighbours_and_other_variables():
    r = qc_reasons(_frame(Rhair={10: -14.0}))
    assert r["Rhair"].iloc[10] == "out_of_range"
    assert (r["Rhair"].iloc[[8, 9, 11, 12]] == "halo").all()
    assert (r["Tair"].iloc[8:13] == "halo").all() and (r["CO2air"].iloc[8:13] == "halo").all()
    assert r["Tair"].iloc[[7, 13]].isna().all()


def test_co2_sentinel_ceiling_and_spike():
    r = qc_reasons(_frame(CO2air={5: -499.0, 20: 2000.0, 30: 1400.0}))
    assert r["CO2air"].iloc[5] == "out_of_range"
    assert r["CO2air"].iloc[20] == "ceiling"
    assert r["CO2air"].iloc[30] == "co2_spike"
    assert r["Tair"].iloc[[20, 30]].isna().all()                                   # suspect values do not spread


def test_led_nan_lamp_par_artifact():
    df = _frame(AssimLight={3: 100.0, 4: 100.0}, Tot_PAR_Lamps={4: 186.0})
    df.iloc[3, df.columns.get_indexer(["int_blue_vip", "int_red_vip", "int_farred_vip", "int_white_vip"])] = np.nan
    r = qc_reasons(df)
    assert r["Tot_PAR_Lamps"].iloc[3] == "led_nan_artifact"
    assert r["Tot_PAR_Lamps"].drop(r.index[3]).isna().all()


def test_humidity_deficit_reference_value():
    # 20 °C: saturation vapour density ≈ 17.3 g/m³
    assert abs(humidity_deficit(20.0, 0.0) - 17.3) < 0.1
    assert humidity_deficit(20.0, 100.0) == 0.0


def test_humdef_mismatch_flags_tair_and_rhair_not_co2_source():
    r = qc_reasons(_frame(HumDef={20: 0.4}))
    assert r["Tair"].iloc[20] == "humdef_mismatch" and r["Rhair"].iloc[20] == "humdef_mismatch"
    assert r["CO2air"].iloc[20] == "halo"                                          # same measuring box
    assert r["Tair"].iloc[[17, 23]].isna().all()


def test_controller_time_inverts_to_utc():
    idx = pd.date_range("2020-03-29 20:00", "2020-03-30 12:00", freq="5min")
    df = pd.DataFrame({"x": np.arange(len(idx), dtype=float)}, index=idx)
    out = to_utc(df).dropna()
    back = controller_time(out.index)
    assert (pd.Series(idx[out["x"].astype(int)]) == pd.Series(back)).all()
