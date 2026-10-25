import numpy as np
import pytest
from scipy import special, stats

from greenhouse_ad.tails import chi2_logsf, f_logsf


def test_matches_scipy_where_scipy_is_finite():
    x = np.array([0.5, 3.0, 11.3, 100.0, 1000.0])
    np.testing.assert_allclose(chi2_logsf(x, 3), stats.chi2.logsf(x, 3), rtol=1e-12)
    np.testing.assert_allclose(chi2_logsf(x, 1.7), stats.chi2.logsf(x, 1.7), rtol=1e-12)
    np.testing.assert_allclose(f_logsf(x / 3, 3, 23_000), stats.f.logsf(x / 3, 3, 23_000), rtol=1e-12)


def test_no_underflow_where_scipy_returns_minus_inf():
    x = np.array([1500.0, 1e4, 1e6])
    assert np.isneginf(stats.chi2.logsf(x, 3)).all()                        # the classic function fails here
    out = chi2_logsf(x, 3)
    assert np.isfinite(out).all() and (np.diff(out) < 0).all()
    a, y = 1.5, x / 2                                                       # asymptotic upper incomplete gamma, k = 3
    asym = (a - 1) * np.log(y) - y - special.gammaln(a) + np.log1p((a - 1) / y)
    np.testing.assert_allclose(out, asym, rtol=1e-6)
    g = f_logsf(np.array([1e4, 1e6]), 3, 23_000)
    assert np.isfinite(g).all() and g[1] < g[0]


def test_nan_passes_through():
    assert np.isnan(chi2_logsf(np.array([np.nan]), 3)).all()
    assert np.isnan(f_logsf(np.array([np.nan]), 3, 100)).all()
