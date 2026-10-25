# Results — method 08: black-box benchmarks (Isolation Forest, LOF, autoencoder)

> Branch `method/08-benchmarks` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/benchmarks.py` · notebook: `notebooks/08_benchmarks/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol, incl. the D22 interior check) · seeds: injection
> `copy_seed` base 0, bootstrap 0, model `random_state` 0

## Method

Purpose (§4.8): are the white-box methods competitive? Not a production candidate. Features: X + the exogenous context of the
white-box residual models (`residual_based.exog`: 3 regime dummies, 4 UTC-hour harmonics, 4 weather variables, 11 set-points),
standardised on the training rows. Score −log10 tail probability of the model's statistic, threshold −log10 α.

| Variant | Model | Features | Tail |
|---------|-------|----------|------|
| **IF-C — primary** (declared before evaluation) | Isolation Forest, 200 trees (Liu et al. 2008) | X + context | validation (§4.8) |
| IF-X | Isolation Forest | X only | validation |
| LOF-C | LOF, novelty, k = 20, 10,000-row training subsample (Breunig et al. 2000) | X + context | validation |
| AE-C | dense autoencoder 32–4–32 (tanh, early stopping); D² of the X reconstruction error | X + context | validation |
| IF-C-tr | as IF-C | X + context | training |

**Explanation.** AE-C: reconstruction-based contributions (Alcalá & Qin 2009) of the X reconstruction error. IF and LOF have no
decomposition; contribution of variable j = occlusion drop max(0, stat(x) − stat(x with x_j at its training mean)).

References re-run on the same injections: S (method 06), E-0.2 (method 07), M (method 02).

## Assumptions checked

- **Isolation Forest** splits within the training range: every value beyond it is isolated at the depth of the most extreme
  training value (scores saturate), and with 25 features a split on the affected variable is rare. Unit test: a 10σ CO₂ excursion
  ranks above the median but does not cross the 1 % threshold.
- **LOF** in novelty mode: scores of the fitted rows are biased — its training tail uses only the 13,000 rows not used for fitting.
- **Autoencoder** with a 4-unit bottleneck for 25 inputs: it cannot copy X through, so the reconstruction error behaves like a
  nonlinear SPE; training stops early on a 10 % validation split (scikit-learn `early_stopping`).

## Fitted parameters

Per compartment: feature means and sds (25 + 25); IF 200 trees on 256-row subsamples; LOF a 10,000-row reference set; AE weights
(25·32 + 32·4 + 4·32 + 32·25 + biases) and the X error covariance; the sorted validation (or training) statistic.

## Calibration (clean data, α = 1 %)

| Compartment | IF-C test | IF-X test | LOF-C test | AE-C test | IF-C-tr test | S test | E-0.2 test | M test |
|-------------|-----------|-----------|------------|-----------|--------------|--------|------------|--------|
| Reference | 0.67 | 0.00 | 0.26 | 0.07 | 2.01 | 0.62 | 0.73 | 0.30 |
| AICU | 0.05 | 0.12 | 0.09 | 0.65 | 0.65 | 2.24 | 1.89 | 0.39 |
| Automatoes | 0.00 | 0.04 | 1.07 | 0.61 | 0.00 | 0.46 | 0.46 | 0.57 |
| Digilog | 0.04 | 0.56 | 0.00 | 0.34 | 0.20 | 1.55 | 1.63 | 1.07 |
| IUACAAS | 0.70 | 0.82 | 0.00 | 0.00 | 0.55 | 0.68 | 0.15 | 0.46 |
| TheAutomators | 3.19 | 0.77 | 1.11 | 2.92 | 2.63 | 1.84 | 1.57 | 0.29 |
| **mean** | **0.77** | **0.39** | **0.42** | **0.76** | **1.01** | **1.23** | **1.07** | **0.51** |

- Validation-tail variants: validation 0.98 % by construction; conservative on test because the wind-down block lifts the
  validation quantile (D15; without the block the validation rate is 0.28–0.56 %).
- Notifications per day: LOF-C 0.20, IF-C 0.35, IF-X 0.44, AE-C 0.81 (S 1.34, E-0.2 0.27, M 0.60).

## Detection

**Real faults (Reference, 7 events).** AE-C 7/7; LOF-C 4/7; IF-X 2/7; IF-C and IF-C-tr **0/7** (S, E-0.2 7/7; M 6/7).

**Summary per detector (pooled; excess = recall − null; interior excess = D22, I2–I5).**

| Detector | Test rate % | Real faults | I1 excess | I2 interior | I3 interior | I4 interior | I5 interior | Mean PR-AUC | Attribution top-1 |
|----------|-------------|-------------|-----------|-------------|-------------|-------------|-------------|-------------|-------------------|
| IF-C | 0.77 | 0/7 | 0.01 | 0.02 | 0.00 | 0.06 | 0.00 | 0.20 | 0.56 (120 events) |
| IF-X | 0.39 | 2/7 | 0.16 | 0.08 | 0.00 | 0.28 | −0.05 | 0.31 | 0.73 |
| LOF-C | 0.42 | 4/7 | 0.32 | 0.02 | 0.02 | 0.20 | 0.09 | 0.36 | 0.92 |
| **AE-C** | 0.76 | 7/7 | 0.71 | 0.13 | 0.09 | 0.47 | 0.14 | 0.51 | 0.89 |
| IF-C-tr | 1.01 | 0/7 | 0.01 | 0.01 | 0.00 | 0.05 | 0.00 | 0.20 | 0.60 |
| S | 1.23 | 7/7 | **0.85** | **0.42** | 0.15 | 0.38 | 0.51 | **0.58** | 0.86 |
| E-0.2 | 1.07 | 7/7 | 0.42 | 0.41 | **0.24** | **0.65** | **0.51** | 0.45 | **0.91** |
| M | 0.51 | 6/7 | 0.72 | 0.21 | 0.02 | 0.48 | −0.07 | 0.43 | 0.86 |

Interior excess and I1 excess are type means over magnitudes; the full grids are in the notebook (§3).

**Paired comparisons (interior excess for I2–I5, harness excess for I1; 95 % bootstrap CI over events).**

| | I1 | in-band I2 | I3 | I4 | I5 |
|---|---|---|---|---|---|
| IF-C − S | −0.84 | −0.31 | −0.14 | −0.32 | −0.51 |
| IF-C − E-0.2 | −0.41 | −0.33 | −0.23 | −0.59 | −0.50 |
| LOF-C − S | −0.53 | −0.32 | −0.13 | −0.18 | −0.43 |
| AE-C − S | −0.14 (−0.18 – −0.10) | −0.22 (−0.27 – −0.17) | −0.06 (−0.09 – −0.02) | **+0.08 (0.02–0.16)** | −0.36 (−0.44 – −0.26) |
| IF-X − M | −0.56 | −0.08 | −0.02 (−0.04–0.00) | −0.20 | +0.01 (−0.01–0.04) |

All differences except the three with CIs shown crossing or above zero have CIs below zero (notebook §4).

## Answer to the §4.8 question

**The white-box methods are not only competitive — they are better.** The best benchmark (AE-C) beats the best white-box model
on no anomaly type: it exceeds S only on I4 (+0.08), where the MEWMA E-0.2 is far ahead (0.65 vs 0.47). The white-box models
carry the explanation in their construction (RBC on a residual whose meaning is known); IF and LOF need an occlusion proxy.

Why: the information is in the *conditional* structure — X given regime, weather and set-points. The residual models encode it
explicitly; tree- and density-based detectors in the joint 25-dimensional space spend their capacity on the 22 context
dimensions. The autoencoder recovers part of it implicitly through a code shared with the context, which is why it is the best
benchmark.

## Failure cases

- **Isolation Forest with context** is blind to the injected and real faults (0/7) — dilution and saturation, not the threshold
  (training tail identical).
- **Validation-tail thresholds** are conservative on test (wind-down, D15) — they slightly favour the false-alarm side, but the
  threshold-free PR-AUC confirms the ranking.
- **Occlusion contributions** are only a proxy: IF-C attributes 0.56 of its few detections correctly.

## For the final comparison

- No benchmark enters the final candidate set; AE-C is kept as the black-box reference.
- Final comparison on `main`: S (state), E-0.2 (accumulation), V (change), M (global baseline) and combinations of them.
