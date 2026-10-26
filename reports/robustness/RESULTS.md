# Results — robustness runs: chronological split, cross-compartment transfer, walk-forward, out-of-sample thresholds

> `main` · protocol **`protocol-v1`** (METHODOLOGY.md §2.2 robustness experiments, outside the main protocol) · evaluated 2026-10-26
> Notebooks: `notebooks/10_robustness/01_chronological.ipynb`, `02_cross_compartment.ipynb` · lab book: EXP-2026-10-26-004
> Walk-forward (c): `notebooks/10_robustness/03_walk_forward.ipynb` · lab book: EXP-2026-10-26-006 · design D28, outcome D29
> Out-of-sample thresholds (d): `notebooks/10_robustness/04_oos_thresholds.ipynb` · lab book: EXP-2026-10-26-007 · design D31, outcome D32
> Harness: `greenhouse_ad.evaluate` with `load(..., split="chronological")` and `evaluate(..., fitted=det)` · seeds: injection
> `copy_seed` base 0, bootstrap 0, model `random_state` 0

## Design (declared before running)

Shortlist, one per family + baseline: **G** (univariate Gaussian bands), **M** (Mahalanobis), **Rc** (context regression),
**S-exo**, **V-exo**, **E-0.2-exo** (static residual, VARX, MEWMA λ = 0.2 — each with the exogenous set-points of its
compartment, D25), **AE-C** (autoencoder, as in method 08). α = 1 %; same injections (D19), interior check (D22) and pooled
intervals as the final comparison.

- **(a) Chronological split** (`splits.chronological_split`, 60 / 20 / 20 %, 1-day buffer, D18 fit mask): train 2019-12-30 →
  03-23, val 03-24 → 04-26, test 04-26 → 05-29 UTC. **H5:** context models (Rc, S-exo, V-exo, E-0.2-exo) degrade less than global
  ones (G, M) — all 8 paired rate differences (global − context) with interval above 0.
- **(b) Transfer**: fit on A (blocked split), evaluate on B with B's own clean rows, injected copies and real faults; 6 × 6 per
  detector. **H6:** over the 30 off-diagonal pairs, each context model has (i) a smaller median calibration distance
  |log10(rate / 1 %)| and (ii) a larger median mean detection excess than both G and M.

## (a) Chronological split

| Detector | blocked test % | chronological test % | w/o wind-down % | per compartment % | notif./day (chrono) |
|---|---|---|---|---|---|
| G | 0.62 (0.26–1.03) | 23.6 (19.1–28.5) | 20.5 | 8.1–33.2 | 5.1 |
| M | 0.51 (0.22–0.90) | 33.9 (28.4–39.5) | 30.1 | 23.7–42.5 | 4.5 |
| Rc | 0.84 (0.38–1.40) | 36.0 (28.5–44.1) | 31.0 | 29.0–43.9 | 6.2 |
| S-exo | 1.24 (0.74–1.78) | 30.5 (23.6–38.4) | 26.1 | 20.7–57.9 | 7.9 |
| **V-exo** | 0.92 (0.57–1.33) | **7.3 (5.6–9.2)** | 6.8 | 3.1–14.5 | 10.4 |
| **E-0.2-exo** | 1.08 (0.48–1.79) | **40.6 (32.4–49.4)** | 35.9 | 26.2–71.8 | 2.8 |
| AE-C | 0.76 (0.21–1.49) | 10.5 (6.0–15.7) | 7.9 | 0.5–21.8 | 2.9 |

- **Drift curve** (median weekly rate over compartments): state models 7–15 % in the last week of April → 48–73 % in the last
  week of May; V-exo 3–10 %; AE-C 0.2 → 30 %. The wind-down block (D15) is not the cause — without it the rates hardly change.
- **H5 — mostly refuted (2 of 8 pairs).** Only V-exo alarms less than G (+16 pp, 11–22) and M (+27 pp, 21–32). Rc (−12 pp),
  S-exo (−7 pp) and E-0.2-exo (−17 pp) alarm *more* than G; against M their differences include 0.
- **Detection** (interior excess; blocked → chronological): I2 E-0.2-exo 0.39 → 0.13, S-exo 0.39 → 0.16; I3 ≤ 0.04 and I4
  ≤ 0.06 for every detector (AE-C I4 0.22); I5 survives for S-exo (0.51 → 0.61) and E-0.2-exo (0.49 → 0.56). Real faults (in the
  training period of this split) 5–7 / 7.

## (b) Cross-compartment transfer

| Detector | diagonal test % (median) | off-diagonal test % median (range) | off pairs within 0.5–2 % | calib. distance off | mean excess diag → off |
|---|---|---|---|---|---|
| G | 0.58 | 1.6 (0.0–27.9) | 7 / 30 | 0.55 | 0.20 → 0.18 |
| M | 0.42 | 2.5 (0.0–30.2) | 5 | 0.54 | 0.29 → 0.21 |
| Rc | 0.80 | 10.9 (0.8–35.9) | 4 | 1.03 | 0.35 → **0.23** |
| S-exo | 1.15 | 32.2 (0.3–93.4) | 1 | 1.50 | 0.45 → 0.18 |
| **V-exo** | 0.89 | **1.5 (0.3–6.5)** | **15** | **0.29** | 0.19 → 0.15 |
| E-0.2-exo | 1.15 | 37.4 (0.9–95.2) | 2 | 1.57 | 0.43 → 0.13 |
| AE-C | 0.47 | 34.9 (2.4–97.2) | 0 | 1.54 | 0.30 → 0.11 |

- The diagonal reproduces the main protocol exactly.
- **H6 — partly supported, not for the recommended detector:** (i) only V-exo is better calibrated than G and M off the
  diagonal; (ii) only Rc detects more. S-exo and E-0.2-exo meet neither.
- What transfers: spike detection (off-diagonal I1 excess 0.23–0.86) and, for Rc / S-exo / E-0.2-exo, some correlation-break
  detection (I2 0.15–0.19); persistent faults do not (I3 ≤ 0.03; I4 0 for S-exo, E-0.2-exo, AE-C).

## (c) Walk-forward — weekly refit on past data only (deployment estimate)

**Design (D28, declared before running).** From block 4 (2020-01-12 23:00 UTC), every detector is refitted at the start of each
7-day block on the fit-mask rows of the trailing **4 weeks** (primary; 2 weeks, 8 weeks and expanding reported) and scores that
week only (1-day warm-up; `greenhouse_ad.walkforward`). Set-points quasi-constant in a window (one value on ≥ 99 % of its rows)
are dropped from that week's model. The protocol's test weeks, injected copies and seeds are unchanged, so every number pairs
with the blocked column. AE-C: 4-week window only, training tail (no validation set exists in walk-forward). Real faults: 4 of 7
scoreable (28–31 January); the December and 8 January events precede the first model.
**H7:** with the 4-week window, E-0.2-exo (i) is calibrated — pooled 95 % interval lower bound ≤ 1 % on the protocol test weeks —
and (ii) is in the shortlist's top group in ≥ 4 of 6 categories.

### Calibration (α = 1 %)

| Detector | blocked test % | **walk-forward 4 w, test weeks %** | walk-forward, all scored weeks % | notif./day (all weeks; blocked) | chronological test % |
|---|---|---|---|---|---|
| G | 0.62 (0.26–1.03) | **1.91 (0.94–3.15)** | 2.83 (1.97–3.90) | 1.52 (0.76) | 23.6 |
| M | 0.51 (0.22–0.90) | 3.39 (1.80–5.51) | 4.89 (3.87–6.03) | 2.74 (0.60) | 33.9 |
| Rc | 0.84 (0.38–1.40) | 3.05 (1.80–4.47) | 6.07 (4.77–7.56) | 3.40 (0.99) | 36.0 |
| S-exo | 1.24 (0.74–1.78) | 3.83 (2.57–5.20) | 5.35 (4.22–6.79) | 3.14 (1.34) | 30.5 |
| V-exo | 0.92 (0.57–1.33) | 1.49 (1.12–1.87) | 1.93 (1.61–2.31) | 3.87 (2.25) | 7.3 |
| **E-0.2-exo** | 1.08 (0.48–1.79) | **7.49 (4.54–10.77)** | 8.60 (7.01–10.40) | 1.57 (0.27) | 40.6 |
| AE-C | 0.76 (0.21–1.49) | 6.85 (4.64–9.26) | 10.15 (8.49–12.07) | 4.87 (0.81) | 10.5 |

Only G has an interval reaching 1 %. Window sensitivity (test weeks %; 2 w / 4 w / 8 w / expanding): G 1.30 / 1.91 / 3.07 / 3.77,
M 3.09 / 3.39 / 4.29 / 5.24, Rc 4.69 / 3.05 / 2.46 / 2.08, S-exo 5.45 / 3.83 / 2.94 / 2.54, V-exo 1.56 / 1.49 / 1.62 / 1.73,
E-0.2-exo 9.93 / 7.49 / 6.17 / 5.24 — longer history helps the context models and hurts the global ones; no window reaches 1 %
for a context model.

**Deployment curve** (median weekly rate over compartments, 4 w): E-0.2-exo 0.3–1.6 % in the three February weeks, 15 % in the
weeks of 19 January and 17 May; median weekly rate per compartment 4.8–6.4 %. The worst three weeks hold 32–55 % of the alarms.

### Detection (interior excess, I1 harness excess; pooled events, 95 % event-bootstrap interval) — blocked → walk-forward 4 w

| Detector | I1 | I2 | I2 in-band | I3 | I4 | I5 | top groups (4 w) |
|---|---|---|---|---|---|---|---|
| G | 0.64 → 0.71 | 0.08 → 0.12 | −0.04 → 0.01 | −0.01 → −0.06 | 0.40 → 0.34 | −0.07 → −0.04 | 1 |
| M | 0.72 → 0.77 | 0.21 → 0.24 | 0.08 → 0.15 | 0.02 → 0.04 | 0.47 → 0.33 | −0.06 → 0.03 | 1 |
| Rc | 0.83 → 0.82 | 0.26 → 0.40 | 0.17 → 0.31 | 0.10 → 0.14 | 0.47 → 0.21 | 0.17 → 0.44 | 4 |
| S-exo | 0.85 → 0.84 | 0.39 → 0.48 | 0.30 → 0.42 | 0.14 → 0.13 | 0.36 → 0.18 | 0.51 → 0.67 | 5 (not I4) |
| V-exo | 0.92 → 0.86 | 0.02 → 0.10 | 0.01 → 0.07 | −0.06 → −0.06 | 0.05 → 0.08 | −0.01 → 0.09 | 1 |
| **E-0.2-exo** | 0.41 → 0.54 | 0.39 → 0.48 | 0.32 → 0.43 | 0.23 → 0.20 | 0.64 → 0.35 | 0.49 → 0.62 | **5 (not I1)** |
| AE-C | 0.71 → 0.80 | 0.13 → 0.43 | 0.11 → 0.39 | 0.09 → 0.11 | 0.46 → 0.12 | 0.15 → 0.69 | 4 |

Intervals per cell in the notebook (§3). Real faults: every detector detects the 4 scoreable events (as under blocked).
Attribution (top-1, event-weighted): 0.73–0.82 (blocked 0.86–0.91).

### H7 — refuted

(i) fails — E-0.2-exo alarms 7.49 % (4.54–10.77) at α = 1 % on the protocol test weeks, ≈ 1.6 notifications a day over all scored
weeks; (ii) holds — top group in 5 of 6 categories. No shortlisted detector passes both: the only calibrated one, G, is in one top
group. The declared decision rule did not foresee this case (a calibrated detector exists but has no breadth); its outcome is
decision D29.

### Exploratory diagnostic (added after the verdict, notebook §7)

E-0.2-exo scores are −log10 empirical training-tail probabilities, which saturate at log10(n + 1) ≈ 3.9 (ratio 1.95) for
n ≈ 8,000 window rows. The out-of-sample 99th percentile of the ratio sits **at that cap** in 4 of 6 compartments (1.50–1.60 in
the other two): next week's 1 % quantile lies beyond the largest score of the window the model was fitted on. No threshold taken
from the training tail could have been calibrated; the excess is spread over the season (median weekly 4.8–6.4 %), not confined
to a few strategy changes.

### Interpretation (walk-forward)

- Weekly refitting removes most of the chronological collapse (E-0.2-exo 40.6 → 7.5 %, S-exo 30.5 → 3.8 %) but not the
  calibration gap: residuals one week ahead are wider than the in-window residuals the threshold is read from. The blocked split
  hid this because its training weeks surround the test weeks.
- The detection profile survives: E-0.2-exo and S-exo stay the broadest detectors, correlation breaks and context swaps are
  detected *better* by models fitted on the last four weeks, and slow drifts (I4) worse — about half the blocked excess for the
  context models.
- What deployment needs is a threshold set on **out-of-sample** scores (e.g. the previous weeks' walk-forward scores), not on the
  training tail — not run here (a method change; see D29).

## (d) Out-of-sample thresholds for the weekly-refit detectors (H8)

**Design (D31, declared before running).** The D28 week models (trailing 4 weeks). Week b is scored on the model's raw statistic
(D², chart T², the analytic Gaussian score for G) divided by τ_b = the 99th percentile of the out-of-sample statistics of the clean
rows of the 4 previous weeks (min 2), each week scored by its own past-only model (`walkforward.OutOfSampleThreshold`). First
recalibrated week: block 6 (2020-01-26 23:00 UTC). AE-C dropped. Everything below is restricted to what is scored, for **every**
setting: test weeks 9, 14, 19; events starting from block 6; the 4 real faults of 28–31 January.
**H8:** E-0.2-exo (i) pooled 95 % interval lower bound ≤ 1 % on test weeks 9/14/19 and (ii) top group of the 6 recalibrated detectors
in ≥ 4 of 6 categories.

### Calibration (α = 1 %, test weeks 9/14/19)

| Detector | blocked | walk-forward, training tail (D28) | **out-of-sample, 4 weeks** | out-of-sample, 2 weeks | out-of-sample, all weeks |
|---|---|---|---|---|---|
| G | 0.37 (0.07–0.69) | 1.56 (0.62–2.61) | 0.60 (0.15–1.15) | 0.88 (0.27–1.79) | 0.46 (0.02–1.19) |
| M | 0.25 (0.07–0.45) | 3.28 (1.32–6.06) | 0.52 (0.15–1.10) | 0.98 (0.22–2.29) | 0.26 (0.07–0.52) |
| Rc | 0.61 (0.23–1.11) | 2.75 (1.38–4.40) | 0.58 (0.23–0.99) | 1.07 (0.58–1.60) | 0.61 (0.15–1.26) |
| S-exo | 1.10 (0.53–1.78) | 3.56 (2.16–5.12) | 1.00 (0.42–1.76) | 1.62 (0.80–2.58) | 0.71 (0.16–1.48) |
| V-exo | 0.59 (0.41–0.78) | 1.24 (0.96–1.55) | 0.69 (0.46–0.96) | 0.85 (0.63–1.08) | 0.55 (0.35–0.82) |
| **E-0.2-exo** | 1.18 (0.46–2.05) | 6.18 (3.86–8.83) | **1.73 (0.62–3.08)** | 2.90 (1.35–4.72) | 0.88 (0.13–1.83) |

**All clean scored weeks from block 6 (deployment), out-of-sample 4 weeks:** G 1.77 % (1.27–2.32), M 1.90, Rc 2.08 (1.39–2.83),
S-exo 2.23, V-exo 1.17 (0.93–1.47), **E-0.2-exo 2.69 % (1.73–3.98)** — 0.46 notifications/day (training tail: 8.18 %, 1.39/day;
blocked test weeks: 0.24/day). The excess sits in the strategy-change weeks: E-0.2-exo median weekly rate ≈ 0 % in February,
2.9 % in the week of 1 March, 2.3–5.4 % in May.

### Detection (interior excess, I1 harness; events from block 6) — blocked / training tail / **out-of-sample 4 w**

| Detector | I1 | I2 | I2 in-band | I3 | I4 | I5 | top groups (oos 4 w) |
|---|---|---|---|---|---|---|---|
| G | 0.65 / 0.69 / 0.62 | 0.08 / 0.08 / 0.08 | −0.03 / −0.02 / −0.02 | −0.01 / −0.05 / −0.03 | 0.44 / 0.36 / 0.39 | −0.03 / −0.04 / −0.03 | 1 |
| M | 0.74 / 0.76 / 0.69 | 0.23 / 0.23 / 0.14 | 0.10 / 0.17 / 0.08 | 0.02 / 0.03 / 0.01 | 0.51 / 0.32 / 0.40 | −0.05 / 0.06 / 0.03 | 1 |
| Rc | 0.84 / 0.83 / 0.81 | 0.29 / 0.40 / 0.33 | 0.20 / 0.34 / 0.29 | 0.12 / 0.15 / 0.14 | 0.51 / 0.24 / 0.40 | 0.24 / 0.52 / 0.19 | 4 |
| S-exo | 0.87 / 0.87 / 0.83 | 0.41 / 0.52 / 0.36 | 0.33 / 0.48 / 0.34 | 0.16 / 0.14 / 0.18 | 0.42 / 0.21 / 0.38 | 0.56 / 0.70 / 0.54 | 5 (not I1) |
| V-exo | 0.94 / 0.90 / 0.93 | 0.02 / 0.12 / 0.07 | 0.03 / 0.10 / 0.06 | −0.05 / −0.05 / −0.04 | 0.06 / 0.09 / 0.13 | 0.04 / 0.12 / 0.07 | 1 |
| **E-0.2-exo** | 0.41 / 0.57 / 0.36 | 0.38 / 0.49 / 0.33 | 0.33 / 0.45 / 0.31 | 0.24 / 0.23 / 0.22 | 0.67 / 0.38 / 0.51 | 0.56 / 0.67 / 0.42 | **5 (not I1)** |

Attribution (out-of-sample 4 w, top-1): 0.81–0.90 (E-0.2-exo 0.90).

**Real faults (4 scoreable, Reference, 28–31 January):** out-of-sample 4 w — **E-0.2-exo 0/4, S-exo 0/4**, G 2/4, M 2/4, Rc 4/4,
V-exo 4/4; blocked and training tail: 4/4 for every detector.

### H8 — supported (as declared)

(i) E-0.2-exo 1.73 % (0.62–3.08) on test weeks 9/14/19 — lower bound ≤ 1 %; (ii) top group in 5 of 6 categories. Detectors passing
(i) and (ii): Rc, S-exo, E-0.2-exo.

### Exploratory diagnostic (added after the verdict, notebook §6) — why the real faults are missed

The threshold is the 99th percentile of the last four weeks, so one week of extreme out-of-sample statistics sets it for the next
four weeks. In Reference the week of 19 January (block 5) has a 99th percentile of 6,238 (18 the week before), and τ is 4,061 in
block 6 and 1,464 in block 7, against 20–40 elsewhere; the four faults reach 65–312 — far above the normal level, below τ. The same
inflation occurs in IUACAAS (τ ≈ 329 in blocks 9–12) and at the end of the season in Digilog (100–169). A quantile of recent
weeks is not robust to a single bad week: an alarm-worthy week raises the threshold that should catch the next one.

### Interpretation (out-of-sample thresholds)

- The calibration gap of D28 is a **threshold** problem: with thresholds from past out-of-sample statistics, the weekly-refit models
  are near nominal on the test weeks (E-0.2-exo 6.18 → 1.73 %) and keep most of their detection breadth.
- Over the whole season the rate is still 1.2–2.7 % (strategy-change weeks), and the threshold estimator is fragile after a bad week —
  the cost is missed real faults in the weeks that follow it. A robust estimator (e.g. the median of weekly quantiles) would address
  this; not run (post hoc).

## Interpretation (a, b)

- The models that are best under the main protocol are the most specific to the period and the compartment they were fitted on.
  Conditioning on set-points and weather explains most of the within-season variance (narrow residuals), but the
  context → climate relation itself changes over the season (lamps stop after March, CO₂ and temperature strategies change) and
  between teams (the set-point coefficients encode a team's strategy). A narrow residual distribution then leaves it quickly.
- The one-step innovation (V-exo) is the robust exception: it only asks whether the next 5 minutes follow from the last 30, which a
  seasonal or strategy shift barely affects — but it is blind to persistent states (I3/I4 ≈ 0 in every setting).
- The blocked split (D10) measures **interpolation** within one season and one compartment; these runs measure extrapolation. The
  recommendation (D23/D25) holds only for detectors fitted on data representative of the period they monitor — in practice,
  refitted as the season and strategy move. A weekly-refit variant was optional in the plan and is not run.

## Limits

- One season; the chronological test (late April–May) is also the period of the largest strategy changes (D15, D20).
- Transfer uses the blocked training rows of A, so A and B cover the same season — only the strategy differs.
- AE-C keeps all set-points (method 08 as evaluated).
