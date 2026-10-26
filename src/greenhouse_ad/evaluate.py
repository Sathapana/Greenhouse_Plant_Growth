"""Evaluation harness: runs the frozen protocol (``METHODOLOGY.md`` §2, tag ``protocol-v1``) for one detector.

It implements §2 and adds no rule of its own, so every method branch is evaluated identically:

1. Per compartment (D17): fit on training rows of ``features.fit_mask`` (D18).
2. **Calibration** on clean validation and test rows (unflagged): false-alarm rate with day- and week-block 95 % intervals
   (D12) and false alarms per day, for each α; validation also without the wind-down block (D15).
3. **Real faults**: detection of the QC hard-fault events (D9, D14; Reference only), scored on all rows.
4. **Injection** (D19): one copy per type × magnitude; recall with its null control, median delay, PR-AUC on test rows,
   top-1 attribution; for I2 the share of injected values outside the training 99 % band; supplementary interior recall
   with its null (D22: alarms away from the event edges).

Optional hook (not part of the ``Detector`` protocol): a detector with a ``calibrate(X_val, context_val)`` method gets the
clean validation rows before ``threshold`` is called — for empirical thresholds ("validation = clean data only, used to set
thresholds", §2.2).

Robustness runs (§2.2, outside the main protocol): ``load(..., split="chronological")`` uses ``splits.chronological_split``;
``evaluate(..., fitted=det)`` evaluates a detector already fitted (and calibrated) on another compartment — fit on A,
evaluate on B with B's own clean rows, real faults and injected copies (B's σ and seeds).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from greenhouse_ad.clean import X_VARS, clean_climate, clean_weather, qc_reasons
from greenhouse_ad.detectors.base import Detector
from greenhouse_ad.features import context, fit_mask, monitored
from greenhouse_ad.injection import KINDS, MAGNITUDES, copy_seed, inject
from greenhouse_ad.io import COMPARTMENTS
from greenhouse_ad.metrics import (alarm_runs, attribution, event_detection, false_alarms_per_day, interior_detection,
                                   pr_auc, rate_with_ci)
from greenhouse_ad.splits import TEST, TRAIN, VAL, blocked_split, chronological_split, wind_down_mask

ALPHAS: tuple[float, ...] = (0.01, 0.001)
HARD_FAULTS = ("out_of_range", "glitch", "humdef_mismatch", "halo")


@dataclass
class CompartmentData:
    name: str
    X: pd.DataFrame
    context: pd.DataFrame
    train: pd.Series          # training ∩ fit mask (D18)
    val: pd.Series            # validation ∩ unflagged
    test: pd.Series           # test ∩ unflagged
    clean: pd.Series          # unflagged rows (donors for I2/I5)
    hard_fault: pd.Series     # rows of real faults incl. halo
    sigma: pd.Series = field(init=False)

    def __post_init__(self):
        self.sigma = self.X[self.train].std()


SPLITS = {"blocked": blocked_split, "chronological": chronological_split}


def load(compartment: str, wx: pd.DataFrame | None = None, split: str = "blocked") -> CompartmentData:
    """Cleaned data of one compartment with the protocol masks; ``split="chronological"`` for the robustness run (§2.2)."""
    if split not in SPLITS:
        raise ValueError(f"unknown split {split!r}")
    d = clean_climate(compartment)
    wx = clean_weather() if wx is None else wx
    split = SPLITS[split](d.index)
    clean = fit_mask(d, exclude_start_up=False)
    reasons = qc_reasons(d)[list(X_VARS)]
    return CompartmentData(name=compartment, X=monitored(d), context=context(d, wx),
                           train=(split == TRAIN) & fit_mask(d), val=(split == VAL) & clean, test=(split == TEST) & clean,
                           clean=clean, hard_fault=reasons.isin(HARD_FAULTS).any(axis=1))


def _alarms(detector: Detector, X: pd.DataFrame, C: pd.DataFrame, alpha: float) -> tuple[pd.Series, pd.Series]:
    s = detector.score(X, C)
    return s, (s > detector.threshold(alpha)).fillna(False)


def _share(flags: pd.Series) -> float:
    """Mean of a nullable boolean column, NaN when every value is missing (events without interior)."""
    m = flags.astype("Float64").mean()
    return float(m) if pd.notna(m) else np.nan


def evaluate(make_detector: Callable[[], Detector], data: CompartmentData, alphas: tuple[float, ...] = ALPHAS,
             kinds: tuple[str, ...] = KINDS, fitted: Detector | None = None) -> dict[str, pd.DataFrame]:
    """Run the protocol for one compartment. Returns tables: calibration, real_faults, events, injection.
    ``fitted``: a detector fitted (and calibrated) elsewhere, used as is (``make_detector`` is then ignored)."""
    X, C = data.X, data.context
    if fitted is not None:
        det = fitted
    else:
        det = make_detector().fit(X[data.train], C[data.train])
        if hasattr(det, "calibrate"):
            det.calibrate(X[data.val], C[data.val])
    wd = wind_down_mask(X.index)
    alpha_main = alphas[0]

    calib = []
    clean_alarms = {}
    for a in alphas:
        scores, alarms = _alarms(det, X, C, a)
        clean_alarms[a] = alarms
        for subset, m in [("val", data.val), ("val w/o wind-down", data.val & ~wd), ("test", data.test)]:
            r = rate_with_ci(alarms[m])
            calib.append({"compartment": data.name, "alpha": a, "subset": subset, **r,
                          "false alarms/day": false_alarms_per_day(alarms[m])})
    calibration = pd.DataFrame(calib)

    faults = pd.DataFrame(columns=["start", "end"])
    if data.hard_fault.any():
        runs = alarm_runs(data.hard_fault)
        faults = event_detection(clean_alarms[alpha_main],
                                 runs.assign(variables="", kind="real fault", magnitude=np.nan)[
                                     ["kind", "magnitude", "start", "end", "variables"]])
        faults.insert(0, "compartment", data.name)

    events, summary = [], []
    lo, hi = X[data.train].quantile(0.005), X[data.train].quantile(0.995)
    cidx = COMPARTMENTS.index(data.name)
    for kind in kinds:
        for mag in MAGNITUDES[kind]:
            inj = inject(X, data.test, kind, mag, data.sigma, copy_seed(cidx, kind, mag),
                         regime=C["regime"], donor_ok=data.clean)
            scores, alarms = _alarms(det, inj.X, C, alpha_main)
            hit = event_detection(alarms[data.test], inj.truth)
            null = event_detection(clean_alarms[alpha_main][data.test], inj.truth)
            att = attribution(det.explain(inj.X, C)[data.test], hit) if hit["detected"].any() else hit.iloc[:0]
            hit = hit.assign(compartment=data.name, null_detected=null["detected"].to_numpy(),
                             interior_detected=interior_detection(alarms[data.test], inj.truth),
                             interior_null=interior_detection(clean_alarms[alpha_main][data.test], inj.truth))
            out_band = []
            for e in inj.truth.itertuples():
                vs = e.variables.split(",")
                w = inj.X.loc[e.start:e.end, vs]
                out_band.append(float(((w < lo[vs]) | (w > hi[vs])).to_numpy().mean()))
            hit["outside_99_band"] = out_band
            events.append(hit)
            summary.append({"compartment": data.name, "kind": kind, "magnitude": mag, "events": len(hit),
                            "recall": hit["detected"].mean() if len(hit) else np.nan,
                            "null recall": null["detected"].mean() if len(null) else np.nan,
                            "median delay (min)": hit.loc[hit["detected"], "delay"].median() / pd.Timedelta("1min")
                            if hit["detected"].any() else np.nan,
                            "PR-AUC": pr_auc(scores[data.test], inj.labels[data.test]),
                            "attribution top-1": att["correct"].mean() if len(att) else np.nan,
                            "outside 99 % band": float(np.mean(out_band)) if out_band else np.nan,
                            "interior recall": _share(hit["interior_detected"]),
                            "interior null": _share(hit["interior_null"])})
    return {"calibration": calibration, "real_faults": faults,
            "events": pd.concat(events, ignore_index=True) if events else pd.DataFrame(),
            "injection": pd.DataFrame(summary)}


def evaluate_all(make_detector: Callable[[], Detector], compartments: tuple[str, ...] = COMPARTMENTS,
                 **kwargs) -> dict[str, pd.DataFrame]:
    """``evaluate`` for every compartment, tables concatenated."""
    wx = clean_weather()
    parts = [evaluate(make_detector, load(c, wx), **kwargs) for c in compartments]
    return {k: pd.concat([p[k] for p in parts if len(p[k])], ignore_index=True) for k in parts[0]}
