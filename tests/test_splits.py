import numpy as np
import pandas as pd

from greenhouse_ad.splits import (BUFFER, ORIGIN, TEST, TRAIN, VAL, blocked_split, chronological_split,
                                  day_number, wind_down_mask)

GRID = pd.date_range(ORIGIN, pd.Timestamp("2020-05-29 22:00", tz="UTC"), freq="5min", name="time_utc")   # clean.to_utc grid


def test_grid_matches_clean_output():
    assert len(GRID) == 47_797


def test_blocked_pattern_and_buffer():
    s = blocked_split(GRID)
    day = day_number(GRID)
    role_of_day = s.groupby(day).agg(lambda r: set(r))
    assert all(len(r) == 1 for r in role_of_day)                                   # roles change only at day boundaries
    role_of_day = role_of_day.map(lambda r: r.pop())
    assert list(role_of_day.iloc[:35:7]) == [TRAIN, TRAIN, TRAIN, VAL, TEST]
    assert role_of_day.iloc[20] == BUFFER and role_of_day.iloc[35] == BUFFER      # day before val, day after test
    assert role_of_day.iloc[19] == TRAIN and role_of_day.iloc[36] == TRAIN
    # no training day touches a held-out day
    held = role_of_day.isin([VAL, TEST])
    train = role_of_day == TRAIN
    assert not (train & (held.shift(1, fill_value=False) | held.shift(-1, fill_value=False))).any()


def test_blocked_shares_match_d12():
    shares = blocked_split(GRID).value_counts(normalize=True)
    assert abs(shares[TRAIN] - 0.58) < 0.01 and abs(shares[VAL] - 0.20) < 0.01
    assert abs(shares[TEST] - 0.17) < 0.01 and abs(shares[BUFFER] - 0.05) < 0.01


def test_subset_index_keeps_roles():
    full = blocked_split(GRID)
    sub = GRID[GRID >= pd.Timestamp("2020-02-01", tz="UTC")]
    assert (blocked_split(sub) == full.loc[sub]).all()


def test_buffer_zero_is_plain_pattern():
    assert BUFFER not in set(blocked_split(GRID, buffer_days=0))


def test_chronological_order_and_buffer():
    s = chronological_split(GRID)
    order = {TRAIN: 0, BUFFER: 1, VAL: 2, TEST: 3}
    assert (np.diff(s.map(order).to_numpy()) >= 0).all()
    buf = s.index[s == BUFFER]
    assert buf[-1] - buf[0] == pd.Timedelta(days=1) - pd.Timedelta("5min")      # rows within 1 day of the first val row


def test_wind_down_is_final_validation_block():
    m = wind_down_mask(GRID)
    assert GRID[m][0] == pd.Timestamp("2020-05-24 23:00", tz="UTC") and GRID[m][-1] == GRID[-1]
    assert (blocked_split(GRID)[m] == VAL).all()                                   # D15: stays in validation
