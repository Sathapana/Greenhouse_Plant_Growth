# Results — method 03: robust Mahalanobis distance (MCD)

> Branch `method/03-robust-mcd` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/robust_mcd.py` · notebook: `notebooks/03_robust-mcd/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol) · seeds: injection `copy_seed` base 0, bootstrap 0,
> FastMCD `random_state` 0

## Method

Score D² and per-variable RBC contributions exactly as method 02 (`RobustMCD` subclasses `Mahalanobis`), but μ̂, Σ̂ from the
reweighted Minimum Covariance Determinant (Rousseeuw 1984; FastMCD, Rousseeuw & Van Driessen 1999) via
`sklearn.covariance.MinCovDet` 1.9.1: h-subset with the smallest det(Σ) → consistency correction (Croux & Haesbroeck 1999) →
reweighting (rows with robust D² ≤ χ²₃(0.975)) → corrected again. Threshold χ²₃(1 − α) (asymptotic; n ≈ 23,000).

| Variant | h (support fraction) | Rationale |
|---------|----------------------|-----------|
| **R75 — primary** (declared before evaluation) | 0.75 n | efficient when contamination ≪ 25 %; training rows are QC-cleaned (D9, D18) |
| R50 | (n + p + 1) / 2 | maximal breakdown point (sklearn default) |

References re-run on the same seeded injections: M (method 02) and G (method 01).

## Assumptions checked

The MCD assumes the bulk of the data is elliptical with a minority of outliers. Unit tests confirm consistency and calibration at
the Gaussian (Σ̂ within 6 %, false-alarm rate 0.7–1.3 % at α = 1 %, ≈ 97.5 % of rows kept) and resistance to a 10 % cluster. On
the greenhouse data the assumption fails:

| Compartment | rows kept (R75) | dropped: night | dropped: day | det Σ̂_R75 / Σ̂_M | det Σ̂_R50 / Σ̂_M | train D² q99 / χ²₃ (R75) | test D² q99 / χ²₃ (R75) |
|-------------|-----------------|----------------|--------------|------------------|------------------|--------------------------|-------------------------|
| Reference | 0.872 | 0.036 | 0.424 | 0.54 | 0.36 | 1.57 | 0.90 |
| AICU | 0.870 | 0.018 | 0.451 | 0.47 | 0.35 | 1.89 | 1.40 |
| Automatoes | 0.878 | 0.033 | 0.205 | 0.43 | 0.30 | 2.23 | 1.30 |
| Digilog | 0.843 | 0.054 | 0.560 | 0.23 | 0.13 | 4.57 | 1.53 |
| IUACAAS | 0.901 | 0.049 | 0.238 | 0.69 | 0.23 | 1.26 | 1.04 |
| TheAutomators | 0.888 | 0.074 | 0.416 | 0.58 | 0.26 | 1.55 | 1.12 |

- The reweighting drops 10–16 % of the rows (2.5 % expected), concentrated in the **day** regime, at controller-clock hours
  11–19 (up to 42 %) and in the spring training blocks 15–22 (up to 69 % in block 22). Lamp regimes: night+lamps 0.3–14 %,
  day+lamps 1–12 %.
- Generalised eigenvalues of (Σ̂_R75, Σ̂_M): 0.30–0.74 (smallest) to 1.05–1.16 (largest) — the robust ellipsoid is narrower in
  one or two directions, about equal in the others. Mean shifts ≤ 0.31σ (R75).
- Exception: Automatoes training block 5 (2020-01-19 23:00 → 01-26 23:00 UTC) loses 51 % of its rows — a candidate atypical week
  (not investigated).

## Fitted parameters

Per compartment μ̂ (3) and Σ̂ (6 unique entries) of the reweighted MCD, plus the support mask; sd ratios robust/classical
0.62–1.02 (Tair), 0.71–0.92 (logit RH), 0.77–0.99 (CO₂) for R75 (notebook §1).

## Calibration (clean data, α = 1 %)

Rate % per compartment (week-block 95 % CI). Mean over compartments in the last row.

| Compartment | R75 test | R75 val w/o wind-down | R50 test | M test (method 02) | G test (method 01) |
|-------------|----------|-----------------------|----------|--------------------|--------------------|
| Reference | 0.57 (0.01–1.65) | 5.20 (0.27–10.66) | 1.22 (0.15–2.98) | 0.30 (0.00–0.89) | 0.45 (0.00–1.34) |
| AICU | 2.91 (0.15–7.11) | 6.10 (0.55–14.78) | 4.35 (0.61–10.52) | 0.39 (0.00–1.16) | 0.66 (0.00–1.95) |
| Automatoes | 2.76 (0.82–5.70) | 6.24 (1.02–13.29) | 4.34 (1.56–8.35) | 0.57 (0.10–1.04) | 0.55 (0.00–1.34) |
| Digilog | 5.59 (1.75–9.14) | 9.38 (0.64–22.02) | 11.43 (3.73–19.87) | 1.07 (0.05–2.81) | 0.88 (0.09–2.28) |
| IUACAAS | 1.24 (0.22–2.26) | 1.00 (0.33–1.71) | 16.89 (5.21–28.62) | 0.46 (0.02–1.20) | 0.58 (0.00–1.75) |
| TheAutomators | 2.01 (0.00–4.03) | 2.95 (0.05–8.17) | 16.82 (12.43–20.90) | 0.29 (0.00–0.86) | 0.58 (0.00–1.53) |
| **mean** | **2.52** | **5.15** | **9.17** | **0.51** | **0.62** |

- R75: 2.5× nominal on test, above 1 % in five of six compartments (the wide week-block intervals exclude 1 % only for Digilog);
  ≈ 2.2 false alarms per day (M ≈ 0.6). Validation is worse (mean 10.7 % with, 5.1 % without the wind-down block) because the
  late-season weeks are what the MCD rejects.
- R50: test 1.2–16.9 %, mean 9.2 %, ≈ 3.3 false alarms per day.
- α = 0.1 %: R75 test mean 0.54 %, R50 4.8 % (M 0.12 %).

## Detection

**Real faults (Reference, 7 events).** All variants 6/7 (same miss: 2019-12-16 11:05, one-row HumDef mismatch).

**Injected anomalies (pooled over compartments; recall at α = 1 % with null; excess = recall − null).**

| Type | Magnitude | Recall R75 (null) | Excess R75 | Excess M | PR-AUC R75 | PR-AUC M | Attribution R75 |
|------|-----------|-------------------|------------|----------|------------|----------|-----------------|
| I1 spike | 2 / 3 / 4 / 6 σ | 0.37 / 0.92 / 0.98 / 1.00 (0.06–0.09) | 0.31 / 0.82 / 0.91 / 0.92 | 0.23 / 0.78 / 0.89 / 0.97 | 0.17 / 0.66 / 0.89 / 1.00 | 0.16 / 0.69 / 0.88 / 1.00 | 0.91–1.00 |
| I2 correlation break | 0.5 / 1 / 1.5 / 2 σ | 0.19 / 0.42 / 0.57 / 0.75 (0.17–0.28) | 0.02 / 0.18 / 0.29 / 0.48 | 0.03 / 0.18 / 0.24 / 0.48 | 0.11 / 0.21 / 0.40 / 0.54 | 0.12 / 0.20 / 0.40 / 0.53 | 0.46–0.79 |
| I3 stuck | 1 / 3 / 6 / 12 h | 0.06 / 0.14 / 0.23 / 0.34 (0.06–0.38) | −0.03 … 0.03 | 0.00 … 0.07 | 0.03–0.45 | 0.03–0.44 | — |
| I4 drift | 1 / 2 / 3 / 4 σ | 0.56 / 0.83 / 0.99 / 1.00 (0.44–0.49) | 0.11 / 0.37 / 0.50 / 0.56 | 0.06 / 0.37 / 0.69 / 0.78 | 0.56 / 0.65 / 0.81 / 0.84 | 0.56 / 0.66 / 0.81 / 0.84 | 0.39–0.73 |
| I5 context | 1 / 3 h | 0.13 / 0.23 (0.15 / 0.26) | −0.02 / −0.03 | −0.03 / −0.05 | 0.03 / 0.05 | 0.05 / 0.06 | — |

PR-AUC of R75 is within ±0.04 of M for every type and magnitude; R50 is lower (e.g. I1 3σ 0.49, I4 4σ 0.81).

**H1 — in-band I2 (355 events, paired, 95 % bootstrap CI over events).**

| Variant | Recall | Excess over its null |
|---------|--------|----------------------|
| R75 | 0.37 (0.32–0.42) | 0.12 (0.07–0.17) |
| R50 | 0.53 (0.48–0.58) | 0.13 (0.08–0.18) |
| M | 0.19 (0.15–0.23) | 0.09 (0.05–0.12) |
| G | 0.08 (0.05–0.11) | −0.03 (−0.05 – −0.01) |

Paired R75 − M: recall +0.18 (0.14–0.22), but excess +0.03 (−0.01–0.07): the extra detections are matched by extra chance
alarms in the same windows.

**Attribution.** Top-1 over detected single-variable events: R75 0.81 (889), R50 0.71 (1000), M 0.86 (734), G 0.90 (612) —
chance alarms dilute it.

## Failure cases

- **Non-elliptical "normal".** Sunny spring days are a normal operating state but lie outside the robust ellipsoid fitted to
  nights and winter; every such hour on test raises false alarms (≈ 2.2/day for R75).
- **Late-season validation weeks** are rejected by the MCD, so validation-based thresholds would be even more distorted than in
  method 02.
- I3 and I5 remain at the null level; I4 excess is lower than M's because the null is twice as high.
- Lower breakdown (R50) amplifies every failure: more rows dropped (17–34 %), narrower Σ̂, 9 % false alarms.

## Answer to the §4.3 question

The classical Σ̂ is **not** inflated mainly by past unlabelled anomalies. What the MCD removes is a regular, structured part of
normal operation (daytime, spring), so the width of the classical ellipsoid reflects a mixture of operating states. Robust
estimation does not narrow "normal" — it mislabels part of it.

## For the next methods

- **04 PCA-MSPC:** keep the classical covariance; the MCD gives no reason to use a robust PCA basis.
- **05 regime-conditional:** the MCD support mask is an independent confirmation that sun × lamps (D13) is the main structure
  (day rows dropped 21–56 %, night ≤ 7 %) — but also of season (blocks 15–22), which regimes alone do not capture. A robust
  estimator *within* a regime may be reasonable once the mixture is removed.
- **06 residual-based:** modelling X from context (irradiance, vents, heating) should absorb the daytime/spring structure that
  makes a single ellipsoid fail.
- Automatoes, 2020-01-19 → 01-26: atypical training week flagged by the MCD — worth a check against the QC flags and the
  strategy log before branch 06.
