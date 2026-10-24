import pandas as pd

from greenhouse_ad.io import excel_to_datetime


def test_excel_epoch():
    assert excel_to_datetime([43815.0])[0] == pd.Timestamp("2019-12-16 00:00")


def test_five_decimal_serial_rounds_to_grid():
    # 0.00347 d = 299.8 s -> must land exactly on 00:05
    assert excel_to_datetime([43815.00347])[0] == pd.Timestamp("2019-12-16 00:05")
