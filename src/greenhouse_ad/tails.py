"""Log tail probabilities without underflow, for detectors that score −log10 p.

``scipy.stats.chi2.logsf`` and ``scipy.stats.f.logsf`` compute log(sf) and return −inf once sf underflows (χ²₃ beyond ≈ 1400);
one-step innovations reach statistics of ≈ 10⁴ on injected spikes (method 06), where −inf breaks rankings (PR-AUC). The
distribution objects of ``scipy.stats.make_distribution`` evaluate ``logccdf`` in log space (log-quadrature where log(ccdf)
underflows) and agree with the classic functions to rounding where those are finite. NaN stays NaN.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

_CHI2 = stats.make_distribution(stats.chi2)
_F = stats.make_distribution(stats.f)


def chi2_logsf(x, df: float) -> np.ndarray:
    """log P(χ²_df > x)."""
    with np.errstate(divide="ignore"):
        return np.asarray(_CHI2(df=df).logccdf(np.asarray(x, dtype=float)), dtype=float)


def f_logsf(x, dfn: float, dfd: float) -> np.ndarray:
    """log P(F(dfn, dfd) > x)."""
    with np.errstate(divide="ignore"):
        return np.asarray(_F(dfn=dfn, dfd=dfd).logccdf(np.asarray(x, dtype=float)), dtype=float)
