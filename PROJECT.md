# Multivariate Anomaly Detection for Greenhouse Micro-Climates

> **Status:** v0.5 (2026-10-26, after the deployment checks — walk-forward refit and out-of-sample thresholds; H7/H8 added,
> §11.2 headline D32) · v0.4 2026-10-26 (post-review checks — set-point leakage, robustness runs, selection stability; H5/H6) · v0.3 2026-10-25 (after the final comparison) · v0.2 2026-10-24 (revised after EDA step 1)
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

H1–H4 stated in v0.1/v0.2 and kept unchanged; verdicts added in v0.3 — evidence in §11 and `reports/final-comparison/RESULTS.md`.
H5–H6 added in v0.4 for the robustness runs promised in `METHODOLOGY.md` §2.2, declared before running (EXP-2026-10-26-004).
H7–H8 added in v0.5 for the deployment checks (walk-forward refit, out-of-sample thresholds), declared before running (D28, D31).

| ID | Hypothesis | Test | Verdict |
|----|------------|------|----------------|
| **H1** | Correlation-breaking anomalies (marginals within normal range, joint structure broken) are missed by univariate thresholds and detected by multivariate methods. | Synthetic injection; recall per anomaly type, univariate baseline vs multivariate methods. | **Supported** |
| **H2** | A single global Mahalanobis model is **miscalibrated** on greenhouse data, because "normal" consists of several regimes (lamps on/off, day/night) and samples are autocorrelated. Regime-conditioning and residual-based scoring restore calibration. | Empirical vs nominal false-alarm rate on clean data; Q–Q plot of D² against χ²ₚ. | **Mostly refuted, reframed** |
| **H3** | Splitting the score into an in-model part (Hotelling T²) and an off-model part (SPE) separates "extreme but consistent" states from "broken relationship" states, and contribution analysis identifies the faulty variable. | Injected faults with known origin; attribution accuracy. | **Split refuted; attribution supported** |
| **H4** *(exploratory)* | Periods flagged as anomalous overlap with physics-based disease-risk windows (sustained low vapour-pressure deficit, air close to dew point). | Overlap statistics between alarms and risk windows. No disease labels exist — this is association, not validation. | **Not supported** |
| **H5** *(v0.4)* | Context-conditioned models degrade less than global ones when trained on the past and tested on the following weeks, because set-points and weather absorb the seasonal change. | Chronological split; paired difference of test false-alarm rates, global − context. | **Refuted for the state models** (only the VARX innovation degrades less) |
| **H6** *(v0.4, open)* | Context-conditioned models transfer better between compartments than global ones. | Fit on A, evaluate on B (6 × 6); calibration distance and detection excess off the diagonal. | **Partly supported** — not for the recommended detector |
| **H7** *(v0.5)* | With weekly refit on the trailing 4 weeks (past data only), the recommended detector stays calibrated and broad. | Walk-forward on the protocol test weeks, paired with the blocked results (D28). | **Refuted** — detection kept, calibration lost (training-tail threshold) |
| **H8** *(v0.5)* | Thresholds taken from past out-of-sample statistics restore calibration of the weekly-refit detector without losing its breadth. | Out-of-sample thresholds, 4 previous weeks; test weeks 9/14/19 (D31). | **Supported as declared** — with two caveats (§11.2) |

## 4. Data

### 4.1 Primary dataset — Autonomous Greenhouse Challenge, 2nd edition (2019)

| Item | Value | Source |
|------|-------|--------|
| Producer | Wageningen University & Research (WUR), Bleiswijk, NL | dataset record |
| Setting | 6 glasshouse compartments of 96 m² (62.5 m² growing area), cherry tomato (cv. *Axiany*): 5 run by AI teams + 1 **Reference** run by Dutch commercial growers | ReadMe + EDA 01 |
| Period | 2019-12-16 00:00 → 2020-05-30 00:00 (166 days), local time | EDA 01 |
| Resolution | 5 min, regular grid, 47,809 time steps per compartment, no duplicates | EDA 01 |
| Content | Outdoor and indoor climate, irrigation, actuator status, requested and realised set-points, resource consumption, harvest, crop parameters | dataset record |
| Format | one folder per compartment (7 CSV each) + `Weather/Weather.csv` + `ReadMe.pdf`, `Economics.pdf` — 46 files, 99 MB extracted | EDA 01 |
| Copy used | Kaggle mirror [`piantic/autonomous-greenhouse-challengeagc-2nd-2019`](https://www.kaggle.com/datasets/piantic/autonomous-greenhouse-challengeagc-2nd-2019), extracted files. **Not verified** against the original 4TU archive (`AutonomousGreenhouseChallenge_edition2.7z`, 8,418,715 bytes, MD5 `2a0c7f3332881caef54ca8f4dc60c9a3`); the Kaggle page states no licence and no provenance, so the 4TU record below is the citation | Kaggle page · EXP-2026-10-26-001 |
| Licence | CC0 (original 4TU record) | dataset record |
| DOI | [10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7](https://doi.org/10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7) | — |
| Record | <https://data.4tu.nl/articles/_/12764777/2> | — |

Full variable list, units and roles: [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md)
(verified in `notebooks/00_eda/01_data_inventory.ipynb`). Key facts:

- **Measured climate state:** `Tair` (°C), `Rhair` (%), `CO2air` (ppm); heating-pipe temperatures `PipeLow`, `PipeGrow` (°C).
- **Actuators:** HPS lamps `AssimLight`, vents `VentLee` / `Ventwind`, energy and blackout curtains `EnScr` / `BlackScr`, CO₂ dosing `co2_dos`, realised set-points `*_vip`.
- **Computed, not measured:** `HumDef` (≈ f(Tair, Rhair)), `Tot_PAR`, `Tot_PAR_Lamps`.
- **Outdoor weather:** temperature, humidity, solar radiation, PAR, wind, rain (5 min).
- **There is no indoor light sensor and no airflow sensor.**

**Why this edition:** small (99 MB extracted), CC0, six compartments that act as a natural "fleet"
(train on one, test on others), rich actuator context for regime conditioning.
Alternative if needed: 3rd edition (2022, lettuce, CC BY 4.0, with images).

### 4.2 Known gaps between the dataset and the motivating scenario

| Gap | Consequence | Decision |
|-----|-------------|----------|
| Glasshouse with ventilation, not a fully closed indoor farm | Outdoor weather drives the indoor climate | Outdoor weather is used as **conditioning context**, not as a monitored variable. |
| Each compartment was run by a different team with its own control strategy | "Normal" is strategy-dependent | Models are fitted **per compartment**; cross-compartment transfer is a separate experiment. |
| No anomaly labels, no disease or pest records | Detection quality cannot be measured directly | Synthetic injection + physics-based risk windows + the few real sensor faults (see §6). |
| Light and airflow are not measured indoors (only lamp status, computed PAR, vent openings) | Light/airflow cannot be monitored variables | Reformulated question: *is the measured climate state consistent with what lamps, vents, screens, heating and weather imply?* → monitored **X** = {`Tair`, logit(`Rhair`/100), `CO2air`} (D6, D11); pipe temperatures, actuators, set-points and weather = context **C** (D6, EDA step 5). |
| Derived columns (`HumDef` ≈ f(Tair, Rhair), r = 0.9975) | Near-singular Σ if included with their inputs | Excluded from X; used as a physics cross-check. |
| Local time with a daylight-saving shift but no gap in the grid (the logger switched inside a 30 March outage) | Diurnal features and regimes misaligned by 1 h | All cleaned data indexed in UTC (D8, EDA step 2). |

### 4.3 Dataset *not* used

`data/Greenhouse_Plant_Growth_Metrics.csv` (Advanced IoT Agriculture, Tikrit University) was
profiled on 2026-10-24 and set aside: it contains plant morphology/physiology only (no climate
variables, no timestamps), and its 30,000 rows are 18 base measurements (6 classes × 3 batches)
replicated with independent Gaussian jitter (within-group CV < 1 % for most variables, up to 3.7 % for ADWR and 14 % for ADWV; within-group
|corr| ≤ 0.016). Effective sample size n = 18 for p = 12 variables makes covariance estimation unusable.

## 5. Scope

**In scope:** climate + actuator time series; unsupervised / one-class anomaly detection;
white-box methods first, black-box methods only as benchmarks; calibration and attribution.

**Out of scope (for now):** image data, yield prediction, control optimisation, real-time deployment.

## 6. Evaluation strategy (summary)

Because there are no labels, evaluation rests on five pillars (details in `METHODOLOGY.md` §2):

1. **Calibration under the null** — on clean held-out data, does the alarm rate match the nominal rate?
2. **Synthetic anomaly injection** into held-out data, with a fixed taxonomy (spike, correlation break,
   stuck sensor, drift, context mismatch) and fixed random seeds, so every method faces the same test.
3. **Physics-based risk windows** as weak, exploratory labels (H4): RH > 90 % sustained ≥ 4 h (D16); secondary VPD < 0.20 kPa ≥ 4 h (D24).
4. **Real sensor faults** — 7 hard-fault events in the Reference compartment (out-of-range values, glitches, HumDef mismatches;
   D9, D14): few, but genuine; kept (flagged, not deleted) as a small real test set. Sub-ambient CO₂ from step 1 turned out to be
   crop uptake, not a fault (EDA step 2).
5. **Interior check** (D22) — alarms away from the edges of injected events, because splices and steps credit change detectors.

## 7. Methods (overview)

One Git branch per method family, all branched from `main` after EDA (see `METHODOLOGY.md` §1).

All eight branches are evaluated and merged into `main` (PRs #1–#8); one-line outcome each (reports in `reports/<method>/`).

| # | Branch | Method | Assumption relaxed | Outcome (v0.3) |
|---|--------|--------|--------------------|----------------|
| 1 | `method/01-univariate-baseline` | Per-variable thresholds (z-score / quantile bands) | — (reference point) | calibrated; blind to in-range correlation breaks (H1 premise) |
| 2 | `method/02-mahalanobis` | Classical Mahalanobis distance, χ² / F thresholds | — (the starting model) | calibrated under the blocked split; sees in-range breaks, weakly |
| 3 | `method/03-robust-mcd` | Minimum Covariance Determinant (MCD) | clean training data | rejects normal sunny/spring operation → miscalibrated; "normal" is a mixture, not contaminated |
| 4 | `method/04-pca-mspc` | PCA-based Multivariate Statistical Process Control: Hotelling T² + SPE, contribution plots | rank/collinearity; type of anomaly | no gain at p = 3; SPE does not isolate breaks |
| 5 | `method/05-regime-conditional` | Regime-wise Mahalanobis; Gaussian Mixture Model (GMM) | single Gaussian regime | regime-only miscalibrated; context regression (regime + diurnal + weather) calibrated and strong |
| 6 | `method/06-residual-based` | Mahalanobis on residuals of VAR / Kalman filter | independence in time | VARX = calibrated change detector; static residual with set-points = best state detector |
| 7 | `method/07-mewma` | Multivariate EWMA / CUSUM control charts | single-time-step detection (slow drifts) | MEWMA on the static residual: best stuck-sensor / drift detection, rare alarms |
| 8 | `method/08-benchmarks` | Isolation Forest, Local Outlier Factor, autoencoder | Gaussian shape altogether | below the white-box models on every anomaly type |

## 8. Deliverables

- Reusable package `src/greenhouse_ad/` (data loading, features, injection, evaluation, detectors).
- EDA report and data dictionary.
- One results report per method branch (`reports/<method>/RESULTS.md`).
- Final comparison: calibration, recall per anomaly type, false alarms/day, detection delay, attribution accuracy —
  delivered in `reports/final-comparison/RESULTS.md` (`notebooks/09_final-comparison/`).
- Robustness and deployment checks: chronological split, cross-compartment transfer, walk-forward refit, out-of-sample
  thresholds — `reports/robustness/RESULTS.md` (`notebooks/10_robustness/`).

## 9. Risks

| Risk | Mitigation |
|------|------------|
| Actual variables differ from expectations | EDA step 1 is a hard gate; this document is revised afterwards. |
| Injected anomalies are too easy / unrealistic | Correlation-break injection preserves marginals by construction; magnitudes calibrated on observed variability. |
| Results specific to one compartment's control strategy | Cross-compartment experiment — run 2026-10-26: context models are strategy-specific (D26). |
| Temporal leakage between train and test | Blocked 7-day split with a 1-day gap buffer (D10, D12); chronological split, walk-forward refit and out-of-sample thresholds as robustness runs — the blocked split proved optimistic for deployment (H7, H8). |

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
| **RBC** | Reconstruction-based contribution — drop in D² when one variable is replaced by its best reconstruction from the others |
| **VARX** | Vector autoregression with exogenous inputs |
| **ARL₀** | In-control average run length — mean time between false-alarm episodes |
| **Interior excess** | Share of injected events with an alarm away from their edges, minus the same share on clean data (D22) |

## 11. Outcome (v0.3 2026-10-25, revised v0.4 and v0.5 2026-10-26)

Final comparison of 15 detectors under `protocol-v1` (`reports/final-comparison/RESULTS.md`, EXP-2026-10-25-016), followed by the
post-review checks of 2026-10-26: set-point leakage (EXP-2026-10-26-003, D25), robustness runs (EXP-2026-10-26-004,
`reports/robustness/RESULTS.md`, D26) and selection stability (EXP-2026-10-26-005).

### 11.1 Hypotheses

| | Verdict | Evidence |
|---|---------|----------|
| **H1** | **Supported.** Multivariate models detect correlation breaks whose values stay inside the marginal bands; univariate bands do not. | Interior excess on in-band I2 breaks: univariate −0.04 (95 % CI −0.06 – −0.02), global Mahalanobis 0.08 (0.04–0.13), context regression 0.17, static residual with set-points 0.33, MEWMA λ = 0.2 0.34; with exogenous set-points only (D25) 0.30 / 0.32. |
| **H2** | **Mostly refuted, reframed.** The global model is calibrated under the blocked split; conditioning on regime labels alone *breaks* calibration; conditioning on continuous context (diurnal, weather, set-points) with an empirical tail is calibrated. χ² limits fail through heavy tails, not autocorrelation. The real calibration risk is temporal: strategy changes (end-of-season wind-down, D15; a CO₂ trial, D20). | Global Mahalanobis 0.51 % (0.22–0.90) at α = 1 %; per-regime Gaussian 1.91 % (1.16–2.76); context residuals 0.84–1.23 %; whitened VARX innovations under χ² 4.6 % (methods 02, 05, 06). |
| **H3** | **Split refuted; attribution supported.** At p = 3 without low-dimensional structure, T² and SPE do not separate anomaly types; reconstruction-based contributions identify the injected variable reliably. | SPE dominates spikes and drifts as often as breaks (method 04); RBC top-1 attribution 0.86–0.91 for the Mahalanobis, residual and chart models. |
| **H4** | **Not supported** (exploratory). Alarms are not more frequent in disease-risk windows; humid nights are normal operation, and context models do not flag them. | Alarm-rate ratio inside / outside D16 windows ≤ 1.30 for all detectors, no interval above 1 (4-h windows); same with the secondary VPD < 0.2 kPa windows (D24): ≤ 1.31. |
| **H5** | **Refuted for the state models.** Trained on 30 Dec – 23 Mar and tested on 26 Apr – 29 May, every detector is miscalibrated; the context models alarm *more* than the global ones. Only the one-step VARX innovation degrades less (2 of 8 pairs). | Test false-alarm rate at α = 1 %: univariate 23.6 %, Mahalanobis 33.9 %, context regression 36.0 %, static residual 30.5 %, MEWMA λ = 0.2 40.6 %, VARX 7.3 %; 6.8–35.9 % without the wind-down block. |
| **H6** | **Partly supported, not for the recommended detector.** Fitted on another compartment, the global models and the VARX innovation stay near 1–2.5 %; the static residual and MEWMA alarm at 32–37 % (median); the context regression keeps the most detection. | Median off-diagonal false-alarm rate: univariate 1.6 %, Mahalanobis 2.5 %, VARX 1.5 %, context regression 10.9 %, static residual 32 %, MEWMA 37 %; detection excess context regression 0.23 vs 0.18–0.21. |
| **H7** | **Refuted.** Refitted weekly on the last 4 weeks, E-0.2-exo keeps its detection breadth (top group 5/6) but alarms 7.5 % at α = 1 %: its threshold is read from the residual tail of the same rows it was fitted on, and residuals one week ahead are wider (the training-tail threshold saturates out of sample in 4/6 compartments). | Test weeks: E-0.2-exo 7.49 % (4.54–10.77), univariate bands 1.91 %, VARX 1.49 %; chronological 40.6 %, blocked 1.08 % (EXP-2026-10-26-006). |
| **H8** | **Supported as declared.** With thresholds from the previous 4 weeks' out-of-sample statistics, E-0.2-exo is near nominal on the test weeks and keeps its breadth. Caveats outside the declared rule: 2.7 % over all scored weeks, and 0/4 real faults — one bad week inflates the 4-week quantile for the following weeks. | Test weeks 9/14/19: E-0.2-exo 1.73 % (0.62–3.08), top group 5/6; all weeks 2.69 % (1.73–3.98), 0.46 notifications/day; real faults E-0.2-exo 0/4, context regression 4/4 (EXP-2026-10-26-007). |

### 11.2 Recommended detector (D23, D25, D26, D32)

**Headline (D32).** In deployment — refitted every week on the last four weeks and alarmed against a threshold taken from the
previous four weeks' *out-of-sample* statistics — **E-0.2-exo** is near the nominal false-alarm rate on the test weeks (1.7 % at
α = 1 %) and keeps its detection breadth (top group in 5 of 6 anomaly categories). Two caveats are part of the headline: over the
whole season it still alarms 2.7 % (about three notifications a week, concentrated in the weeks of strategy changes), and its
threshold is fragile after a single bad week — in the Reference compartment such a week raised the next threshold a hundred-fold
and hid the four real faults that followed. The **context regression (Rc)** is the robust alternative: 0.6 % on the test weeks (2.1 % over
the season), top group in 4 of 6 categories, and it still catches the 4 scoreable real faults.

**The detector.** MEWMA (λ = 0.2) on the static context residual, with exogenous set-points only — X minus a linear prediction
from regime, UTC-hour harmonics, instantaneous weather and the climate set-points that are schedules in that compartment (two
feedback set-points dropped: Automatoes' minimum window position, Digilog's CO₂ set-point, D25); alarms explained per variable
(RBC, top-1 attribution 0.90). Under the main protocol (blocked split, one fit per compartment): 1.08 % (0.48–1.79), all 7 real
faults, about two notifications a week.

- **How it was chosen.** The declared primary of method 07 was λ = 0.05; λ = 0.2 was selected after seeing the test results of
  15 candidates, because validation could not serve for selection (wind-down, D15). Its reported numbers are therefore
  optimistic. The choice itself is stable: the selection rule, re-applied to 2000 resamples of test weeks, events and real faults,
  picks it in 98 % (EXP-2026-10-26-005).
- **From evaluation to deployment (D26, D28–D32).** The blocked split fits on weeks surrounding the test weeks (interpolation).
  Never refitted, the detector fails (40.6 % when trained on December–March and tested on May; 37 % on another compartment).
  Refitted weekly with its own training-tail threshold, it keeps its detection but alarms 7.5 % (H7 refuted). Thresholds from
  past out-of-sample statistics close most of that gap (H8). The one-step VARX innovation is the drift- and transfer-robust
  change detector in every setting, but it is blind to stuck sensors and drifts.
- **Alternative** when isolated spikes matter more than stuck sensors and drifts: the Bonferroni combination with the static
  residual (K-SE; evaluated with all set-points under the main protocol only).

### 11.3 What the project learned

1. **"Normal" is conditional.** The information is in X *given* context; most of the work is choosing exogenous context
   (regime, time of day, weather, set-points) and excluding feedback variables (vents and pipes react to X within the step).
2. **Calibrate on the statistic's own training tail.** Gaussian limits (χ², F, the textbook MEWMA covariance) fail on these
   residuals; validation quantiles are distorted by strategy changes.
3. **Detectors specialise.** One-step innovations detect changes, static residuals detect states, accumulating charts detect
   persistence; an evaluation must be able to tell them apart (interior check, D22).
4. **White-box was not a handicap.** The best black-box benchmark (autoencoder) is below the context-residual models on every
   anomaly type.
5. **Check every context column for feedback.** Realised set-points are mostly schedules, but two were computed from the climate;
   a feedback column leaks the true climate into synthetic tests and would follow a faulty sensor in a real one (D25).
6. **Interpolation is not extrapolation.** The models that win within the season are the most specific to it: narrow residuals
   leave their range fastest when the season or the grower's strategy changes (H5, H6). Detectors are to be refitted, and an
   evaluation should report both regimes.
7. **A threshold is part of the model.** Refitting fixes the model, not its calibration: a threshold read from the training tail
   is optimistic one week ahead, and only a threshold estimated on out-of-sample statistics is calibrated in deployment (H7, H8).
   That estimator must itself be robust — a quantile of recent weeks is raised by the very anomalies it should catch.

### 11.4 Limits and open points

- One season, one crop, six compartments; anomalies mostly synthetic (D19); 7 real faults, all in one compartment.
- H4 rests on a proxy duration (D16) and has no disease labels.
- Open: Baptista et al. RH-duration classes (paywalled full text) — the 4 h of D16 stays a proxy; VPD limits read in an extension fact sheet only (D24, EXP-2026-10-26-002).
- The recommended detector was selected on the test data; its levels are optimistic, and no unseen data set has confirmed it
  (§11.5).
- The feedback test of the set-points is weak against a purely contemporaneous feedback, and the real-fault check covers one
  compartment (D25).
- Robustness: the chronological test period is also the period of the largest strategy changes. The walk-forward and
  out-of-sample runs drop the first test week and three real faults (no past model yet); their H8 numbers rest on 3 test weeks.
- Deployment: with out-of-sample thresholds the recommended detector still alarms 2.7 % over the season and misses the 4
  scoreable real faults after one week of extreme statistics (D32); the threshold estimator is not robust.

### 11.5 Perspectives

- **Confirmatory test on unseen data** (D27 — kept as a perspective): before downloading, freeze detector (E-0.2-exo with weekly refit and out-of-sample
  thresholds), λ, α, context columns, fitting and cleaning rules and the allowed adaptations (column mapping, time-zone handling) in a tag `confirm-v1`, with
  written *relative* predictions (calibration interval around 1 %; E-0.2-exo above the global Mahalanobis model on in-band
  correlation breaks); evaluate once. Candidate: Autonomous Greenhouse Challenge 1st edition (2018, cucumber, same Bleiswijk
  facility, six compartments incl. a growers' reference, CC0; column names to verify); alternatives: 4th edition (2024, dwarf
  tomato; licence not stated) and 3rd edition (2021–22, lettuce). A miss may reflect domain shift (crop, season), not overfitting.
- **Robust out-of-sample threshold** — e.g. the median of the weekly 99th percentiles, or excluding weeks whose statistics exceed
  a multiple of the previous threshold — to stop one bad week from raising the next threshold (D32; not run: it would be a third
  change chosen after seeing results, so it belongs with the confirmatory test).
- **Literature** — Baptista et al.'s RH-duration classes (library access) to replace the proxy duration of the risk windows.
