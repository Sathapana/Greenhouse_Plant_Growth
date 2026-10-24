"""Loaders for the WUR Autonomous Greenhouse Challenge, 2nd edition (2019) raw files.

Raw layout (``data/raw/``)::

    <Compartment>/GreenhouseClimate.csv   5-min indoor climate, actuators, set-points
    <Compartment>/GrodanSens.csv          5-min root-zone (slab) sensors
    <Compartment>/Resources.csv           daily resource consumption
    <Compartment>/CropParameters.csv      weekly crop measurements
    <Compartment>/Production.csv          harvest dates
    <Compartment>/LabAnalysis.csv         bi-weekly irrigation / drain chemistry
    <Compartment>/TomQuality.csv          bi-weekly fruit quality (time column malformed)
    Weather/Weather.csv                   5-min outdoor weather station

Time convention
---------------
The first column is an Excel serial date (days since 1899-12-30) stored with 5 decimals,
i.e. a rounding error of up to ~0.4 s. Timestamps are therefore rounded to the sampling
grid (default 5 min). They are **naive local time**: a +1 h solar-time shift appears
between 2020-03-29 and 2020-03-30 (daylight saving), while the grid itself has no gap.
See ``data/DATA_DICTIONARY.md``.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
COMPARTMENTS: tuple[str, ...] = (
    "Reference", "AICU", "Automatoes", "Digilog", "IUACAAS", "TheAutomators",
)
EXCEL_EPOCH = pd.Timestamp("1899-12-30")


def excel_to_datetime(serial, freq: str | None = "5min") -> pd.DatetimeIndex:
    """Convert Excel serial dates to a DatetimeIndex, optionally rounded to ``freq``."""
    days = pd.to_numeric(pd.Series(serial), errors="coerce")
    idx = pd.DatetimeIndex(EXCEL_EPOCH + pd.to_timedelta(days, unit="D"))
    return idx.round(freq) if freq else idx


def read_raw_csv(path: str | Path, freq: str | None = "5min") -> pd.DataFrame:
    """Read one raw CSV: clean headers, parse the Excel time column, coerce to numeric."""
    df = pd.read_csv(path, skipinitialspace=True)
    df.columns = [c.strip().lstrip("%").strip() for c in df.columns]
    time_col = df.columns[0]
    idx = excel_to_datetime(df.pop(time_col).to_numpy(), freq=freq)
    df = df.apply(pd.to_numeric, errors="coerce")
    df.index = idx
    df.index.name = "time_local"
    return df


def _check(compartment: str) -> None:
    if compartment not in COMPARTMENTS:
        raise ValueError(f"Unknown compartment {compartment!r}; expected one of {COMPARTMENTS}")


def load_climate(compartment: str, raw_dir: str | Path = RAW_DIR) -> pd.DataFrame:
    """5-min indoor climate, actuator status and set-points of one compartment."""
    _check(compartment)
    return read_raw_csv(Path(raw_dir) / compartment / "GreenhouseClimate.csv")


def load_weather(raw_dir: str | Path = RAW_DIR) -> pd.DataFrame:
    """5-min outdoor weather (shared by all compartments)."""
    return read_raw_csv(Path(raw_dir) / "Weather" / "Weather.csv")


def load_all_climate(raw_dir: str | Path = RAW_DIR) -> pd.DataFrame:
    """All compartments stacked, indexed by (compartment, time_local)."""
    frames = {c: load_climate(c, raw_dir) for c in COMPARTMENTS}
    return pd.concat(frames, names=["compartment", "time_local"])
