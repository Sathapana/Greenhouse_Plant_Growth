"""Monitored feature matrix X (``METHODOLOGY.md`` §2.1).

X = {Tair, logit(Rhair/100), CO2air} (decisions D6, D11). Relative humidity is bounded at 100 %
and strongly left-skewed; the logit makes it near-symmetric (EDA 03).

Fitting uses only rows that are unflagged and non-missing in *all* monitored variables
(``fit_mask``); the other rows stay in the evaluation sets (D7, D9).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from greenhouse_ad.clean import X_VARS

X_COLS: tuple[str, ...] = ("Tair", "logit_rh", "CO2air")
LOGIT_EPS = 1e-4   # clip RH/100 to [eps, 1 − eps]: RH = 100 % (saturated, valid) stays finite


def logit_rh(rh):
    """``log(p / (1 − p))`` with ``p = rh / 100`` clipped to ``[LOGIT_EPS, 1 − LOGIT_EPS]``; NaN stays NaN."""
    p = np.clip(np.asarray(rh, dtype=float) / 100, LOGIT_EPS, 1 - LOGIT_EPS)
    out = np.log(p / (1 - p))
    return pd.Series(out, index=rh.index, name="logit_rh") if isinstance(rh, pd.Series) else out


def monitored(df: pd.DataFrame) -> pd.DataFrame:
    """X with columns ``X_COLS``, same index as ``df`` (a cleaned climate frame)."""
    return pd.DataFrame({"Tair": df["Tair"], "logit_rh": logit_rh(df["Rhair"]), "CO2air": df["CO2air"]},
                        index=df.index)


def fit_mask(df: pd.DataFrame) -> pd.Series:
    """True where every monitored variable is present and unflagged (rows a detector may be fitted on)."""
    flagged = df[[f"qc_{v}" for v in X_VARS]].any(axis=1)
    return (~flagged & df[list(X_VARS)].notna().all(axis=1)).rename("fit_ok")
