"""Detector interface (``METHODOLOGY.md`` §2.1) — every method branch implements it.

``X`` = monitored variables (``features.monitored``), ``context`` = conditioning variables (``features.context``).
Detectors are fitted per compartment (D17) on ``features.fit_mask`` rows of the training set (D18); the evaluation code
only calls these four methods, so it never changes between branches.
"""
from __future__ import annotations

from typing import Protocol, runtime_checkable

import pandas as pd


@runtime_checkable
class Detector(Protocol):
    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "Detector":
        """Learn "normal" from training rows (already restricted to the fit mask)."""
        ...

    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series:
        """Anomaly score per row: higher = more anomalous, same index as ``X`` (NaN where it cannot be scored)."""
        ...

    def threshold(self, alpha: float) -> float:
        """Alarm threshold for a nominal false-alarm rate ``alpha`` (analytical or set on validation data)."""
        ...

    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame:
        """Per-variable contribution to the score: same index as ``X``, one column per column of ``X`` (white-box
        requirement). Larger = more responsible; used for attribution accuracy (H3)."""
        ...
