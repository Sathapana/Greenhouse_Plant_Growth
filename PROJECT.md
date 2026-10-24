# Multivariate Anomaly Detection for Greenhouse Micro-Climates

> **Status:** framing — v0.1 (2026-10-24)
> Companion documents: [`METHODOLOGY.md`](METHODOLOGY.md) (how) · [`PROGRESS.md`](PROGRESS.md) (where we are)

---

## 1. Motivation

A controlled-environment greenhouse is regulated through several **coupled** climate variables:
air temperature, relative humidity, light (natural + supplementary lamps), CO₂ and air exchange
(ventilation, heating). These variables co-vary for physical reasons — e.g. switching lamps on
adds sensible heat, which raises temperature and lowers relative humidity at constant absolute
humidity.

Monitoring each variable against its own min/max band (univariate thresholds) misses a class of
faults: states where **every variable is individually "safe" but their combination is unusual**.
Such correlation-breaking states (e.g. lamps on without the expected temperature rise, or rising
humidity while lamps run) can indicate sensor faults, actuator failures, or micro-climates
favourable to fungal disease and pests.

The project studies **multivariate anomaly detection**, starting from the Mahalanobis distance
and progressively relaxing its assumptions, with a strict **white-box** requirement: every alarm
must be explainable in terms of the physical variables that caused it.

## 2. Problem statement

Given multivariate climate and actuator time series from greenhouse compartments:

1. Learn a statistical model of **normal** joint behaviour of the climate variables,
   conditional on known context (lamp state, day/night, outdoor weather).
2. Score each time step (or window) by how incompatible it is with that model.
3. Set alarm thresholds with a **controlled false-alarm rate**.
4. For each alarm, attribute it to the variables / relationships responsible.

## 3. Hypotheses

| ID | Hypothesis | Test |
|----|------------|------|
| **H1** | Correlation-breaking anomalies (marginals within normal range, joint structure broken) are missed by univariate thresholds and detected by multivariate methods. | Synthetic injection; recall per anomaly type, univariate baseline vs multivariate methods. |
| **H2** | A single global Mahalanobis model is **miscalibrated** on greenhouse data, because "normal" consists of several regimes (lamps on/off, day/night) and samples are autocorrelated. Regime-conditioning and residual-based scoring restore calibration. | Empirical vs nominal false-alarm rate on clean data; Q–Q plot of D² against χ²ₚ. |
| **H3** | Splitting the score into an in-model part (Hotelling T²) and an off-model part (SPE) separates "extreme but consistent" states from "broken relationship" states, and contribution analysis identifies the faulty variable. | Injected faults with known origin; attribution accuracy. |
| **H4** *(exploratory)* | Periods flagged as anomalous overlap with physics-based disease-risk windows (sustained low vapour-pressure deficit, air close to dew point). | Overlap statistics between alarms and risk windows. No disease labels exist — this is association, not validation. |

## 4. Data

### 4.1 Primary dataset — Autonomous Greenhouse Challenge, 2nd edition (2019)

| Item | Value | Source |
|------|-------|--------|
| Producer | Wageningen University & Research (WUR), Bleiswijk, NL | dataset record |
| Setting | 6 high-tech glasshouse compartments, ~6 months of cherry tomato (cv. *Axiany*) | dataset record |
| Content | Outdoor and indoor climate, irrigation, actuator status, requested and realised set-points, resource consumption, harvest, crop parameters | dataset record |
| Format | single archive `AutonomousGreenhouseChallenge_edition2.7z`, 8,418,715 bytes, MD5 `2a0c7f3332881caef54ca8f4dc60c9a3` | dataset record |
| Licence | CC0 | dataset record |
| DOI | [10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7](https://doi.org/10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7) | — |
| Record | <https://data.4tu.nl/articles/_/12764777/2> | — |

> ⚠️ **Unverified until EDA step 1.** Expected (not yet confirmed) climate variables: air temperature,
> relative humidity, CO₂ concentration, PAR (photosynthetically active radiation), lamp status,
> vent opening, heating-pipe temperature, at a few-minute resolution. The real variable list,
> units, resolution and time span are established in `notebooks/00_eda/01_data_inventory`.

**Why this edition:** small (8 MB), CC0, six compartments that act as a natural "fleet"
(train on one, test on others), rich actuator context for regime conditioning.
Alternative if needed: 3rd edition (2022, lettuce, CC BY 4.0, with images).

### 4.2 Known gaps between the dataset and the motivating scenario

| Gap | Consequence | Decision |
|-----|-------------|----------|
| Glasshouse with ventilation, not a fully closed indoor farm | Outdoor weather drives the indoor climate | Outdoor weather is used as **conditioning context**, not as a monitored variable. |
| Each compartment was run by a different team with its own control strategy | "Normal" is strategy-dependent | Models are fitted **per compartment**; cross-compartment transfer is a separate experiment. |
| No anomaly labels, no disease or pest records | Detection quality cannot be measured directly | Synthetic injection + physics-based risk windows (see §6). |

### 4.3 Dataset *not* used

`data/Greenhouse_Plant_Growth_Metrics.csv` (Advanced IoT Agriculture, Tikrit University) was
profiled on 2026-10-24 and set aside: it contains plant morphology/physiology only (no climate
variables, no timestamps), and its 30,000 rows are 18 base measurements (6 classes × 3 batches)
replicated with independent Gaussian jitter (within-group CV ≈ 0.01–0.1 %, within-group
|corr| ≤ 0.016). Effective sample size n = 18 for p = 12 variables makes covariance estimation unusable.

## 5. Scope

**In scope:** climate + actuator time series; unsupervised / one-class anomaly detection;
white-box methods first, black-box methods only as benchmarks; calibration and attribution.

**Out of scope (for now):** image data, yield prediction, control optimisation, real-time deployment.

## 6. Evaluation strategy (summary)

Because there are no labels, evaluation rests on three pillars (details in `METHODOLOGY.md` §5):

1. **Calibration under the null** — on clean held-out data, does the alarm rate match the nominal rate?
2. **Synthetic anomaly injection** into held-out data, with a fixed taxonomy (spike, correlation break,
   stuck sensor, drift, context mismatch) and fixed random seeds, so every method faces the same test.
3. **Physics-based risk windows** (VPD, dew-point margin) as weak, exploratory labels (H4).

## 7. Methods (overview)

One Git branch per method family, all branched from `main` after EDA (see `METHODOLOGY.md` §1).

| # | Branch | Method | Assumption relaxed |
|---|--------|--------|--------------------|
| 1 | `method/01-univariate-baseline` | Per-variable thresholds (z-score / quantile bands) | — (reference point) |
| 2 | `method/02-mahalanobis` | Classical Mahalanobis distance, χ² / F thresholds | — (the starting model) |
| 3 | `method/03-robust-mcd` | Minimum Covariance Determinant (MCD) | clean training data |
| 4 | `method/04-pca-mspc` | PCA-based Multivariate Statistical Process Control: Hotelling T² + SPE, contribution plots | rank/collinearity; type of anomaly |
| 5 | `method/05-regime-conditional` | Regime-wise Mahalanobis; Gaussian Mixture Model (GMM) | single Gaussian regime |
| 6 | `method/06-residual-based` | Mahalanobis on residuals of VAR / Kalman filter | independence in time |
| 7 | `method/07-mewma` | Multivariate EWMA / CUSUM control charts | single-time-step detection (slow drifts) |
| 8 | `method/08-benchmarks` | Isolation Forest, Local Outlier Factor, autoencoder | Gaussian shape altogether |

## 8. Deliverables

- Reusable package `src/greenhouse_ad/` (data loading, features, injection, evaluation, detectors).
- EDA report and data dictionary.
- One results report per method branch (`reports/<method>/RESULTS.md`).
- Final comparison: calibration, recall per anomaly type, false alarms/day, detection delay, attribution accuracy.

## 9. Risks

| Risk | Mitigation |
|------|------------|
| Actual variables differ from expectations | EDA step 1 is a hard gate; this document is revised afterwards. |
| Injected anomalies are too easy / unrealistic | Correlation-break injection preserves marginals by construction; magnitudes calibrated on observed variability. |
| Results specific to one compartment's control strategy | Cross-compartment experiment. |
| Temporal leakage between train and test | Strictly chronological splits with a gap buffer. |

## 10. Glossary

| Term | Meaning |
|------|---------|
| **D²** | Squared Mahalanobis distance, (x − μ)ᵀ Σ⁻¹ (x − μ) |
| **χ²ₚ** | Chi-squared distribution with p degrees of freedom (p = number of variables) |
| **PAR** | Photosynthetically Active Radiation (400–700 nm light) |
| **VPD** | Vapour Pressure Deficit — saturation minus actual water-vapour pressure; low VPD ⇒ humid air, wet leaves |
| **MCD** | Minimum Covariance Determinant — robust estimator of location and covariance |
| **PCA** | Principal Component Analysis |
| **MSPC** | Multivariate Statistical Process Control |
| **T²** | Hotelling's T² — Mahalanobis distance inside the retained principal-component subspace |
| **SPE / Q** | Squared Prediction Error — squared distance from the principal-component subspace |
| **GMM** | Gaussian Mixture Model |
| **VAR** | Vector AutoRegression |
| **EWMA / MEWMA** | (Multivariate) Exponentially Weighted Moving Average |
| **CUSUM / MCUSUM** | (Multivariate) Cumulative Sum control chart |
| **LOF** | Local Outlier Factor |
| **PR-AUC** | Area under the precision–recall curve |
| **CV** | Coefficient of variation (std / mean) |
