# Results — robustness runs: chronological split and cross-compartment transfer

> `main` · protocol **`protocol-v1`** (METHODOLOGY.md §2.2 robustness experiments, outside the main protocol) · evaluated 2026-10-26
> Notebooks: `notebooks/10_robustness/01_chronological.ipynb`, `02_cross_compartment.ipynb` · lab book: EXP-2026-10-26-004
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

## Interpretation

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
