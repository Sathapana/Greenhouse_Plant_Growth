# Results — method 02: global Mahalanobis distance

> Branch `method/02-mahalanobis` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/mahalanobis.py` · notebook: `notebooks/02_mahalanobis/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol) · seeds: injection `copy_seed` base 0, bootstrap 0

## Method

D²(x) = (x − μ̂)ᵀ Σ̂⁻¹ (x − μ̂) on X = {Tair, logit RH, CO2air}; μ̂, Σ̂ = sample mean and covariance of the training rows
(D18 fit mask), one model per compartment (D17). Score = D².

| Variant | Threshold(α) | `explain` |
|---------|--------------|-----------|
| **M — primary** (declared before evaluation) | p(n+1)(n−1)/(n(n−p)) · F⁻¹(1 − α; p, n − p) | reconstruction-based contribution (RBC) |
| M-val | (1 − α) quantile of D² on clean validation rows (`calibrate` hook) | RBC |
| M-white, M-part | as M (same scores, same alarms) | ZCA-whitened z_j² / partial d_j(Σ̂⁻¹d)_j — attribution comparison only |

**RBC** (Alcalá & Qin 2009, *Automatica* 45(7), 1593–1600): RBC_j = (Σ̂⁻¹d)_j² / (Σ̂⁻¹)_jj with d = x − μ̂ — the drop in D² when
variable j is replaced by its best reconstruction from the other variables. Non-negative and χ²₁ under the model, so it reads on
the same scale for every variable; it does not sum to D². The whitened and partial decompositions sum to D² (partial can be
negative).

## Assumptions checked

| Compartment | n train | cond(R) | Mardia b₂ (Gaussian 15) | train D² q99 / χ²₃ | test D² q99 / χ²₃ |
|-------------|---------|---------|-------------------------|---------------------|--------------------|
| Reference | 23,255 | 3.2 | 14.9 | 0.98 | 0.64 |
| AICU | 23,259 | 4.7 | 14.9 | 0.99 | 0.76 |
| Automatoes | 23,282 | 4.2 | 17.3 | 1.26 | 0.87 |
| Digilog | 23,288 | 2.6 | 18.4 | 1.32 | 1.05 |
| IUACAAS | 23,287 | 5.2 | 14.2 | 0.98 | 0.86 |
| TheAutomators | 23,288 | 7.9 | 15.2 | 1.00 | 0.82 |

- **Conditioning:** fine (cond(R) ≤ 7.9; cond(Σ̂) 4·10⁴–1.5·10⁵ only reflects units, ppm vs logit).
- **Gaussianity:** joint kurtosis near Gaussian except Automatoes and Digilog; training upper tail 1.09–1.33× χ²₃ at the 99.9 % level.
- **Finite-sample correction:** irrelevant at n ≈ 23,000 (F threshold 11.349 vs χ²₃ 11.345 at α = 1 %).
- **Q–Q vs χ²₃:** test D² lies *below* χ²₃ over the whole body in all six compartments: Σ̂ is wider than the test weeks need.
  Calibration is therefore conservative, and the same width costs sensitivity (see H1).

## Fitted parameters

Per compartment, μ̂ (3), Σ̂ (6 unique entries). Correlations: ρ(T, logit RH) −0.36 … −0.68, ρ(T, CO₂) −0.32 … +0.26,
ρ(logit RH, CO₂) 0.02 … 0.34 (full table in notebook §2).

## Calibration (clean data, α = 1 %)

Rate % per compartment (week-block 95 % CI). Mean over compartments in the last row.

| Compartment | M test | M val w/o wind-down | M val | M-val test | G test (method 01) |
|-------------|--------|---------------------|-------|------------|--------------------|
| Reference | 0.30 (0.00–0.89) | 1.04 (0.00–2.20) | 0.94 (0.06–2.12) | 0.31 (0.00–0.93) | 0.45 (0.00–1.34) |
| AICU | 0.39 (0.00–1.16) | 1.48 (0.25–3.26) | 2.22 (0.57–4.47) | 0.20 (0.00–0.60) | 0.66 (0.00–1.95) |
| Automatoes | 0.57 (0.10–1.04) | 2.13 (0.40–4.29) | 6.72 (0.77–18.13) | 0.00 (0.00–0.00) | 0.55 (0.00–1.34) |
| Digilog | 1.07 (0.05–2.81) | 2.03 (0.45–3.81) | 7.16 (0.82–19.90) | 0.36 (0.00–1.08) | 0.88 (0.09–2.28) |
| IUACAAS | 0.46 (0.02–1.20) | 0.30 (0.00–0.63) | 2.37 (0.07–7.46) | 0.00 (0.00–0.00) | 0.58 (0.00–1.75) |
| TheAutomators | 0.29 (0.00–0.86) | 0.99 (0.00–2.90) | 1.06 (0.02–2.69) | 0.26 (0.00–0.78) | 0.58 (0.00–1.53) |
| **mean** | **0.51** | **1.33** | **3.41** | **0.19** | **0.62** |

- M: every test interval contains 1 %; ≈ 0.6 false alarms per day (G ≈ 0.8). At α = 0.1 %: test 0.00–0.42 % (mean 0.12 %).
- Validation with the wind-down block is inflated exactly as for G (D15); the sensitivity check removes it.
- **H2 (global model miscalibrated) is not supported under the blocked split**: no regime or autocorrelation failure on test;
  the only miscalibration is the end-of-season strategy change.
- **M-val:** the wind-down block raises validation thresholds up to 2.5× (Automatoes 2.0–2.5×, IUACAAS 1.9–2.0×, Digilog
  1.4–1.5×; without the block 0.82–1.23×) → test rate 0.00–0.36 % and lower recall. Empirical thresholds rejected.

## Detection

**Real faults (Reference, 7 events).** M and M-val: 6/7, the same events as G (miss: 2019-12-16 11:05, one-row HumDef mismatch).

**Injected anomalies — M vs G (pooled over compartments; recall at α = 1 %; null = same windows on clean data).**

| Type | Magnitude | Recall M | Recall G | Null | PR-AUC M | PR-AUC G | Attribution M (RBC) | Median delay M |
|------|-----------|----------|----------|------|----------|----------|---------------------|----------------|
| I1 spike | 2 / 3 / 4 / 6 σ | 0.23 / 0.80 / 0.93 / 1.00 | 0.16 / 0.64 / 0.88 / 1.00 | 0.00–0.04 | 0.16 / 0.69 / 0.88 / 1.00 | 0.05 / 0.37 / 0.75 / 1.00 | 0.96–1.00 | 0 min |
| I2 correlation break | 0.5 / 1 / 1.5 / 2 σ | 0.10 / 0.28 / 0.33 / 0.60 | 0.09 / 0.20 / 0.16 / 0.33 | 0.07–0.11 | 0.12 / 0.20 / 0.40 / 0.53 | 0.11 / 0.15 / 0.28 / 0.37 | 0.17 / 0.82 / 0.67 / 0.85 | 28–96 min |
| I3 stuck | 1 / 3 / 6 / 12 h | 0.05 / 0.03 / 0.08 / 0.22 | 0.05 / 0.02 / 0.08 / 0.12 | 0.03–0.15 | 0.03–0.44 | 0.03–0.36 | — | — |
| I4 drift | 1 / 2 / 3 / 4 σ | 0.29 / 0.59 / 0.96 / 1.00 | 0.23 / 0.38 / 0.88 / 1.00 | 0.22–0.28 | 0.56 / 0.66 / 0.81 / 0.84 | 0.55 / 0.59 / 0.77 / 0.81 | 0.33 / 0.67 / 0.77 / 0.81 | 11–17 h |
| I5 context | 1 / 3 h | 0.06 / 0.13 | 0.10 / 0.18 | 0.09 / 0.18 | 0.05 / 0.06 | 0.04 / 0.07 | — | — |

Attribution: pooled over detected single-variable events (notebook §7). Null shown for M; G's null is within ±0.04.

**H1 — correlation breaks inside the marginal range.** 355 I2 events whose injected values all stay inside the training 99 % bands
(same seeded events for M and G; 95 % bootstrap CI over events, seed 0):

| | Recall | 95 % CI |
|---|--------|---------|
| M | 0.19 | 0.15–0.23 |
| G | 0.08 | 0.05–0.11 |
| null (M alarms on clean data) | 0.10 | 0.07–0.14 |
| M − G (paired) | +0.11 | 0.08–0.15 |
| M − null (paired) | +0.09 | 0.05–0.13 |

Discordant pairs: 42 events detected by M only, 2 by G only. In-band M recall by magnitude 0.10 / 0.17 / 0.20 / 0.39
(null 0.07–0.15). **H1 is supported**: the multivariate model sees in-band breaks that bands do not, but only breaks of
≥ 1.5σ clearly, and with recall below 0.4.

**Attribution (H3 groundwork).** RBC top-1 = 0.86 over 734 detected single-variable events; whitened 0.85, partial 0.86 on the
same events, so the choice of decomposition hardly matters. G: 0.90 over 612 events (a different, easier set: M detects more of
the small events). Low values at I2 0.5σ and I4 1σ come from chance alarms (recall ≈ null).

## Failure cases

- **Small in-band breaks** (I2 0.5–1σ): in-band recall 0.10–0.17 against a null of 0.07–0.11. The global Σ̂ mixes day and night,
  lamp regimes and all training weeks, so the "normal" ellipsoid is wide (test D² below χ²₃) and a break must be large to leave it.
- **I3 stuck values and I5 context swaps** at the null level, as for G: a static, context-free model cannot see them.
- **I4 slow drift**: detected only once it is large (median delay 11–17 h).
- **Empirical thresholds** set on validation are distorted by the wind-down block (D15).
- A channel mismatch with plausible values (HumDef-only fault) remains invisible to any model of X.

## For the next methods

- **03 robust MCD:** does a robust Σ̂ shrink the ellipsoid (training upper tail 1.09–1.33× χ²₃ suggests outlying training rows)
  and raise in-band I2 recall without losing calibration?
- **04 PCA-MSPC:** with cond(R) ≤ 7.9 and no low-dimensional structure (EDA 06), T²/SPE splitting has little room at p = 3 — the
  test is whether SPE isolates correlation breaks better than RBC on D².
- **05 regime-conditional / 06 residual:** the sensitivity gap is the width of the global Σ̂; conditioning on regime or
  predicting X from context should narrow it — but must avoid the ≈ 3× false-alarm rate seen for regime bands (method 01, EDA 06).
- **06/07 residual / MEWMA:** I3, I5 and slow I4 remain at or near the null level here.
