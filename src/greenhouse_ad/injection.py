"""Synthetic anomaly injection into test data (``METHODOLOGY.md`` §2.3).

One injected copy = one compartment × one type × one magnitude: up to ``N_EVENTS`` non-overlapping events, at least
``MIN_GAP`` apart, placed only on ``eligible`` rows (test set, unflagged). Values are taken from the clean data; the
ground-truth table records every event (start, end, kind, variables, magnitude, realised size).

Magnitudes are relative to σ = the training standard deviation of each monitored variable in its compartment (D17),
or are durations. Types:

``I1`` spike            one variable + sign·k·σ for 1–3 steps                                     magnitude = k
``I2`` correlation break one variable's ``SWAP_DURATION`` segment replaced by the same variable at the same clock time
                         on another day (±1–14 days) whose rows are in the same regime (≥ 90 %); values come from the
                         clean data, so marginals are preserved            magnitude = minimum RMS break k (σ units)
``I3`` stuck sensor      one variable held at its last value before the segment                      magnitude = hours
``I4`` drift             one variable + linear ramp from 0 to sign·k·σ over ``DRIFT_DURATION``         magnitude = k
``I5`` context mismatch  all variables of a night segment replaced by the same clock time on another day with the
                         opposite lamp state (night ↔ night+lamps; ±1–14 days), context unchanged   magnitude = hours

Parameters are proposed in decision D19 (``PROGRESS.md``) and fixed at ``protocol-v1``.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

KINDS: tuple[str, ...] = ("I1", "I2", "I3", "I4", "I5")
MAGNITUDES: dict[str, tuple[float, ...]] = {"I1": (2, 3, 4, 6), "I2": (0.5, 1, 1.5, 2), "I3": (1, 3, 6, 12),
                                            "I4": (1, 2, 3, 4), "I5": (1, 3)}
N_EVENTS = 20
MIN_GAP = pd.Timedelta("12h")          # between the end of one event and the start of the next
DRIFT_DURATION = pd.Timedelta("24h")
SPIKE_STEPS = (1, 3)                    # inclusive range of spike lengths
SWAP_DURATION = pd.Timedelta("3h")      # I2 segment length
SWAP_SHIFT_DAYS = 14                    # I2 donor: ±1 … ±14 days
CONTEXT_SHIFT_DAYS = 14                 # I5 donor: ±1 … ±14 days
REGIME_MATCH = 0.9                      # I2: share of rows whose regime equals the donor row's regime
SEED = 0
STEPS_PER_DAY = 288


@dataclass
class Injected:
    X: pd.DataFrame            # injected copy of X
    labels: pd.Series          # True on rows inside an event
    truth: pd.DataFrame        # one row per event


def copy_seed(compartment: int, kind: str, magnitude: float, replicate: int = 0) -> np.random.SeedSequence:
    """Deterministic seed for one injected copy (compartment = index in ``io.COMPARTMENTS``)."""
    return np.random.SeedSequence([SEED, compartment, KINDS.index(kind), int(round(10 * magnitude)), replicate])


def _windows_ok(ok: np.ndarray, length: int) -> np.ndarray:
    """Start positions s with ok[s : s + length] all True."""
    c = np.r_[0, np.cumsum(ok.astype(int))]
    n = len(ok) - length + 1
    return np.flatnonzero(c[length:length + n] - c[:n] == length) if n > 0 else np.array([], dtype=int)


def inject(X: pd.DataFrame, eligible: pd.Series, kind: str, magnitude: float, sigma: pd.Series,
           seed: np.random.SeedSequence | int, regime: pd.Series | None = None, donor_ok: pd.Series | None = None,
           n_events: int = N_EVENTS, min_gap: pd.Timedelta = MIN_GAP) -> Injected:
    """Inject up to ``n_events`` events of one type and magnitude into a copy of ``X``.

    ``eligible``: rows that may be modified (test ∩ unflagged). ``sigma``: per-column training sd. ``regime``: D13
    labels (needed for I2, I5). ``donor_ok``: rows whose clean values may be copied (default: no NaN in X).
    """
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}")
    if kind in ("I2", "I5") and regime is None:
        raise ValueError(f"{kind} needs the regime")
    rng = np.random.default_rng(seed)
    step = X.index[1] - X.index[0]
    A = X.to_numpy(dtype=float).copy()
    orig = X.to_numpy(dtype=float)
    cols = list(X.columns)
    sig = sigma.reindex(cols).to_numpy(dtype=float)
    ok = eligible.reindex(X.index, fill_value=False).to_numpy(dtype=bool)
    dok = (X.notna().all(axis=1) if donor_ok is None else donor_ok.reindex(X.index, fill_value=False)).to_numpy(dtype=bool)
    reg = None if regime is None else regime.reindex(X.index).astype("string").fillna("").to_numpy()
    gap = int(min_gap / step)

    def length_of(m: float) -> int:
        if kind == "I1":
            return int(rng.integers(SPIKE_STEPS[0], SPIKE_STEPS[1] + 1))
        if kind == "I4":
            return int(DRIFT_DURATION / step)
        if kind == "I2":
            return int(SWAP_DURATION / step)
        return int(pd.Timedelta(hours=m) / step)

    taken = np.zeros(len(A), dtype=bool)        # rows of accepted events
    events = []
    max_len = {"I1": SPIKE_STEPS[1], "I2": int(SWAP_DURATION / step), "I4": int(DRIFT_DURATION / step)}.get(
        kind, int(pd.Timedelta(hours=magnitude) / step))
    candidates = rng.permutation(_windows_ok(ok, max_len))
    for s in candidates:
        if len(events) >= n_events:
            break
        L = length_of(magnitude)
        lo, hi = max(0, s - gap), min(len(A), s + L + gap)
        if taken[lo:hi].any() or not ok[s:s + L].all():
            continue
        rec = {"kind": kind, "magnitude": magnitude, "start": X.index[s], "end": X.index[s + L - 1]}
        if kind in ("I1", "I2", "I3", "I4"):
            j = int(rng.integers(len(cols)))
            rec["variables"] = cols[j]
        if kind == "I1":
            sign = rng.choice([-1.0, 1.0])
            A[s:s + L, j] = orig[s:s + L, j] + sign * magnitude * sig[j]
            rec["size"] = magnitude
        elif kind == "I3":
            if s == 0 or np.isnan(orig[s - 1, j]):
                continue
            A[s:s + L, j] = orig[s - 1, j]
            rec["size"] = float(np.sqrt(np.mean((A[s:s + L, j] - orig[s:s + L, j]) ** 2)) / sig[j])
        elif kind == "I4":
            sign = rng.choice([-1.0, 1.0])
            A[s:s + L, j] = orig[s:s + L, j] + sign * magnitude * sig[j] * np.arange(1, L + 1) / L
            rec["size"] = magnitude
        else:                                                    # I2, I5: copy from another day
            span = SWAP_SHIFT_DAYS if kind == "I2" else CONTEXT_SHIFT_DAYS
            shifts = rng.permutation(np.r_[-span:0, 1:span + 1])
            target = reg[s:s + L]
            if kind == "I5":
                if not (np.all(target == "night") or np.all(target == "night+lamps")):
                    continue
                want = "night+lamps" if target[0] == "night" else "night"
            found = None
            for d in shifts:
                ds = s + d * STEPS_PER_DAY
                if ds < 0 or ds + L > len(A) or not dok[ds:ds + L].all():
                    continue
                donor_reg = reg[ds:ds + L]
                if kind == "I2":
                    if np.mean(donor_reg == target) < REGIME_MATCH:
                        continue
                    rms = np.sqrt(np.mean((orig[ds:ds + L, j] - orig[s:s + L, j]) ** 2)) / sig[j]
                    if rms < magnitude:
                        continue
                    found = (d, ds, rms)
                    break
                if np.all(donor_reg == want):
                    rms = np.sqrt(np.mean(((orig[ds:ds + L] - orig[s:s + L]) / sig) ** 2))
                    found = (d, ds, rms)
                    break
            if found is None:
                continue
            d, ds, rms = found
            if kind == "I2":
                A[s:s + L, j] = orig[ds:ds + L, j]
            else:
                A[s:s + L] = orig[ds:ds + L]
                rec["variables"] = ",".join(cols)
                rec["target_regime"] = target[0]
            rec["donor_shift_days"] = int(d)
            rec["size"] = float(rms)
        taken[s:s + L] = True
        events.append(rec)

    truth = pd.DataFrame(events, columns=["kind", "magnitude", "start", "end", "variables", "size", "donor_shift_days",
                                          "target_regime"]).sort_values("start").reset_index(drop=True)
    truth.insert(0, "event", np.arange(len(truth)))
    labels = pd.Series(False, index=X.index, name="injected")
    for start, end in zip(truth["start"], truth["end"]):
        labels.loc[start:end] = True
    return Injected(pd.DataFrame(A, index=X.index, columns=cols), labels, truth)
