# Methodology

> **Status:** v1.0 (2026-10-25) — evaluation protocol (§2) **frozen at tag `protocol-v1`**. Any change to §2 bumps the tag
> (`protocol-v2`) and invalidates earlier results until re-run (§1, rule 4).
> Lives on `main` only. Framing: [`PROJECT.md`](PROJECT.md) · Log: [`PROGRESS.md`](PROGRESS.md)

---

## 1. Repository workflow

```text
main ──●── EDA ──●── shared pipeline ──●── tag protocol-v1 ──┬─────────────●── merge ──●── final comparison
       │ docs       src/greenhouse_ad     (splits, injection, │             ↑ (PR)
       │            (io, features)         metrics frozen)    ├─ method/01-univariate-baseline
       │                                                      ├─ method/02-mahalanobis
       │                                                      ├─ method/03-robust-mcd
       │                                                      ├─ method/04-pca-mspc
       │                                                      ├─ method/05-regime-conditional
       │                                                      ├─ method/06-residual-based
       │                                                      ├─ method/07-mewma
       │                                                      └─ method/08-benchmarks
```

**Rules**

1. `PROJECT.md`, `METHODOLOGY.md`, `PROGRESS.md` are edited **on `main` only** (avoids merge conflicts;
   one source of truth).
2. EDA and the shared pipeline (`src/greenhouse_ad/`: loading, cleaning, features, splits, injection,
   metrics, detector interface) are built on `main` **before** any method branch is created.
3. Method branches are created from tag `protocol-v1`. A branch only adds:
   `src/greenhouse_ad/detectors/<method>.py`, `notebooks/<NN>_<method>/`, `reports/<method>/RESULTS.md`.
4. A change to shared code is made on `main` first, then `main` is merged into every open branch —
   so all methods are always evaluated under the **same** protocol. Any protocol change bumps the tag
   (`protocol-v2`) and invalidates earlier results until re-run.
5. A finished branch is merged back into `main` (pull request), so the final comparison runs on
   `main` with all detectors available. Branches are kept (not deleted) for history.

Rule 5 decided 2026-10-24 (decision D5 in `PROGRESS.md`).

## 2. Shared contracts (defined on `main`, frozen at `protocol-v1`)

### 2.1 Detector interface

Every method implements the same interface so the evaluation code never changes:

```python
class Detector(Protocol):
    def fit(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> "Detector": ...
    def score(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.Series: ...
        # higher = more anomalous, same index as X
    def threshold(self, alpha: float) -> float: ...
        # alarm threshold for nominal false-alarm rate alpha (analytical or empirical)
    def explain(self, X: pd.DataFrame, context: pd.DataFrame | None = None) -> pd.DataFrame: ...
        # per-variable contribution to the score (white-box requirement — mandatory)
```

`X` = monitored climate variables {Tair, Rhair, CO2air} (D6); `context` = conditioning variables (lamp state, sun,
regime, heating-pipe temperatures and other actuators, outdoor weather, set-points) — used by conditional methods,
ignored by the others.
Relative humidity enters X as `logit(Rhair/100)` (bounded at 100 %, strongly left-skewed otherwise; D11, EDA step 3).
Built by `features.monitored` (X), `features.fit_mask` (rows to fit on) and `features.context` (C: `sun`, `lamps`,
`regime` per D13, `clock_hour` on the climate computer's clock, actuators, computed light + QC flag, set-points, weather).
`features.diurnal` gives the UTC-hour harmonics (sin/cos, 1st–2nd) for conditional methods (D21; shared helper, not a protocol change).
Context columns must be exogenous — not computed by the controller from X. Actuators react to X within the step (D13) and are not
used by the residual models; of the realised set-points, `window_pos_lee_vip` (Automatoes) and `co2_vip` (Digilog) are feedback
and are dropped in those compartments (`setpoints=` column tuple; D25, EXP-2026-10-26-003). Choosing context columns is a
detector setting, made on training rows only.

### 2.2 Data splits

- **Blocked** per compartment (D10, EDA step 3): consecutive 7-day blocks assigned in the repeating pattern
  train · train · train · validation · test (≈ 60 / 20 / 20 %), so every season and strategy appears in each set.
  A **1-day gap buffer** of training data on both sides of every validation/test block is dropped (D12, EDA step 4:
  the anomaly decorrelates within ≈ 4 h; buffers of 0–3 days change exceedance by ≤ 0.5 pp). Resulting shares
  ≈ 58 / 20 / 17 % train / validation / test, 5 % buffer. Data stay at the native **5-min** step (coarser steps hide
  the real faults). Block length and buffer are fixed at `protocol-v1`.
- Why not chronological: with the first 60 % as training, clean late-April–May data exceed training 99 % bands
  2–27 % of the time (nominal 1 %) because of seasonal and strategy drift — a calibration failure H2 does not test.
- **End-of-season wind-down (D15, EDA step 6):** the final partial block (2020-05-24 23:00 → 05-29 UTC) is a validation
  block in which four teams stopped CO₂ enrichment — a strategy no training block contains. It stays in validation;
  every calibration result is also reported without it (`splits.wind_down_mask`) as a sensitivity check.
- **Robustness experiment:** a chronological split (train on the past, test on the following weeks) is still run,
  separately, to report how each method degrades under drift. Run 2026-10-26 (`evaluate.load(split="chronological")`,
  `notebooks/10_robustness/`, `reports/robustness/RESULTS.md`): every detector miscalibrated (7–41 % at α = 1 %); the blocked
  split measures interpolation within the season, so results hold for detectors refitted on representative data (D26).
- Validation = clean data only, used to set thresholds.
- Test = clean copy (for calibration) + injected copy (for detection).
- **Unit of modelling (D17, EDA step 8):** one model per compartment — every detector is fitted and evaluated on its own
  compartment; compartments are combined only at the metric level (§2.4). "Normal" is strategy-specific: a model borrowed
  from another compartment alarms 0.07–28 % at α = 1 %, and pooled models are calibrated only by being wider (less sensitive).
- **Fit mask (D18):** detectors are fitted on training rows that are unflagged and after the start-up weeks
  (`features.fit_mask`; before 2019-12-30 23:00 UTC excluded); those rows stay in the data.
- Cross-compartment experiment (robustness, not the main protocol): fit on compartment A, evaluate on compartment B
  (`evaluate(..., fitted=det)`; run 2026-10-26: global models transfer at 1.6–2.5 %, context models at 11–37 % off-diagonal, D26).
- **Walk-forward experiment (robustness, deployment estimate; D28):** every detector refitted weekly on the fit-mask rows of
  the trailing 4 weeks (2 / 8 weeks / expanding also reported) and scored on the following week only, from block 4 on
  (`greenhouse_ad.walkforward`); the protocol's test weeks, injected copies and seeds are unchanged, so results pair with the
  blocked split. Set-points quasi-constant within a window are dropped from that week's model.
  Out-of-sample thresholds (D31): each week's alarm level = the 99th percentile of the detector's raw statistic over the clean
  rows of the previous 4 weeks, each scored by its own past-only model (`walkforward.OutOfSampleThreshold`).

### 2.3 Anomaly injection taxonomy

Injected **only** into test data (test ∩ unflagged rows), per compartment (D17), with fixed seeds
(`injection.copy_seed(compartment, kind, magnitude)`, base seed 0), logged as a ground-truth table
(`event, kind, magnitude, start, end, variables, size, donor_shift_days, target_regime`). Implementation: `greenhouse_ad.injection`.

| Code | Type | Construction | Marginals preserved? | Purpose |
|------|------|--------------|----------------------|---------|
| I1 | Spike | add k·σ to one variable for 1–3 steps | no | control — univariate should catch it |
| I2 | **Correlation break** | replace a segment of one variable by the same variable from another day **in the same regime** (time-shift swap) | **yes** for small breaks; partly not for large ones (reported) | the core "hidden anomaly" (H1) |
| I3 | Stuck sensor | hold one variable constant over a window | approx. | common real fault |
| I4 | Drift | add a slow linear ramp to one variable | at first | slow degradation (MEWMA) |
| I5 | Context mismatch | insert lamps-on climate during lamps-off context (or vice versa) | yes | contextual anomaly (regime methods) |

**Parameters (D19, protocol check EXP-2026-10-25-005).** σ = training standard deviation of the variable in its
compartment. One injected copy of the test set per compartment × type × magnitude, ≤ 20 events per copy, ≥ 12 h between
events.

| Code | Magnitude grid | Details |
|------|----------------|---------|
| I1 | k ∈ {2, 3, 4, 6} σ | random sign, 1–3 steps, one random variable |
| I2 | minimum RMS break k ∈ {0.5, 1, 1.5, 2} σ | 3-h segment; donor = same clock time ±1–14 days, regime agreement ≥ 90 %, values from clean rows; every I2 result reports the share of injected values outside the training 99 % band (0.3 / 4.9 / 12.6 / 17.2 % in the check) |
| I3 | {1, 3, 6, 12} h | held at the last value before the segment |
| I4 | k ∈ {1, 2, 3, 4} σ | linear ramp from 0 to ±k·σ over 24 h |
| I5 | {1, 3} h | night segment (lamps off ↔ lamps on) replaced, all variables, by the same clock time ±1–14 days with the opposite lamp state; context unchanged |

### 2.4 Metrics

| Metric | Measured on | Question answered |
|--------|-------------|-------------------|
| Empirical false-alarm rate vs nominal α | clean test | Is the threshold calibrated? (H2) |
| False alarms per day | clean test | Is it usable by a grower? |
| Event-wise recall, per injection type | injected test | What does it catch? (H1) |
| Point-wise PR-AUC | injected test | Threshold-free ranking quality |
| Mean detection delay | injected test (I3, I4) | How fast? |
| Attribution accuracy (top-k contribution = injected variable) | injected test | Is the explanation right? (H3) |

PR-AUC is preferred over ROC-AUC because anomalies are rare.

**Detection rules (D19; `greenhouse_ad.metrics`).** Alarm = score > `threshold(α)`; consecutive alarm rows form one alarm run
(= one notification; false alarms per day = runs per day). An injected event is detected if an alarm falls in
[start, end + 1 h]; delay = first alarm − start. Every recall is reported with its **null control** — the same event windows
evaluated on the clean data — because long windows collect chance alarms (15–27 % in the check). Attribution: for detected
single-variable events, the top-1 variable of `explain` at the first alarm. Calibration results are reported with and without
the wind-down block (D15).

**Interior check (D22; supplementary, not a detection rule).** For events longer than 30 min, an alarm in
[start + 15 min, end − 15 min], reported with its null (the same interior windows on clean data). Spliced (I2, I5) and
stepped (end of I3, I4) injections create discontinuities at the event edges that one-step change detectors react to
(method 06); the interior recall shows whether the anomalous *state* is detected. `metrics.interior_detection`;
columns `interior_detected` / `interior_null` (events) and `interior recall` / `interior null` (injection summary).

**Uncertainty (D12).** Alarms and anomalies come in runs, so rows are not independent (EDA step 4: n_eff ≈ 1–10 % of the
row count). Every rate metric is reported with a 95 % **block-bootstrap** interval, resampling whole days and whole
weekly blocks (B = 2000, fixed seed); i.i.d. binomial intervals are not used. Comparisons between methods pool
compartments where possible.

## 3. Phase 0 — Exploratory Data Analysis (on `main`)

Notebooks in `notebooks/00_eda/`. Each step ends with a short written conclusion in `PROGRESS.md`.

| Step | Notebook | Content | Output / decision |
|------|----------|---------|-------------------|
| 1 | `01_data_inventory` | List files, variables, units, resolution, time span per compartment | `data/DATA_DICTIONARY.md`; **gate:** revise `PROJECT.md` §4 |
| 2 | `02_data_quality` | Daylight-saving correction (locate the 29→30 March 2020 shift); the 71-row logging outage; flat-lines; physically impossible values; `AssimLight` vs `Tot_PAR_Lamps` inconsistency; AICU CO₂ ≥ 2000 ppm; Tair > 35 °C episodes | cleaning rules → `src/greenhouse_ad/clean.py` |
| 3 | `03_univariate` | Distributions per variable, per compartment, per regime | candidate univariate bands (baseline) |
| 4 | `04_temporal` | Daily cycles, trends, autocorrelation (ACF), stationarity | gap-buffer length; resampling step |
| 5 | `05_actuator_response` | Response of climate to lamps / vents / heating, with time lags (cross-correlation) | regime definition; context variables |
| 6 | `06_multivariate` | Correlation and covariance per regime, condition number of Σ, PCA scree, multivariate normality (Mardia), Q–Q of D² vs χ²ₚ | how badly Mahalanobis assumptions fail — baseline for H2 |
| 7 | `07_physics_features` | Derived VPD, dew point, absolute humidity; consistency with any provided humidity-deficit variable | feature set; risk-window definition (H4) |
| 8 | `08_compartments` | Differences between compartments / control strategies | per-compartment vs pooled modelling decision |

**Cleaning principle: flag, don't delete.** Values that look faulty are the anomalies this project wants to detect.
Cleaning produces a boolean `qc_flag` column per variable; detectors are *fitted* on unflagged data, but flagged
rows stay in the evaluation sets (they are the real-fault test set — `PROJECT.md` §6, pillar 4).

End of phase 0 → freeze §2 → tag `protocol-v1` → create method branches.

### 3.1 Physics-derived features

Saturation vapour pressure (Tetens form, T in °C, result in kPa):

$$e_s(T) = 0.6108 \exp\!\left(\frac{17.27\,T}{T + 237.3}\right), \qquad \mathrm{VPD} = e_s(T)\left(1 - \frac{RH}{100}\right)$$

Dew point via the Magnus formula; dew-point margin = T_air − T_dew. Implemented in `greenhouse_ad.physics` (EDA step 7);
these features are deterministic in (Tair, Rhair) and are **not** added to X — they serve interpretation and H4.
Disease-risk thresholds (EDA step 7, checked first-hand 2026-10-25): **RH > 90 %** is sourced (Baptista et al. 2011, 2012;
NC State Extension); a sourced duration is **not available** (Baptista et al.'s duration classes are in the paywalled full
text, EXP-2026-10-26-002). VPD limits (Prenger & Ling, OSU Extension AEX-804-01, read 2026-10-26): infection most damaging
below 0.20 kPa, fungal survival best below 0.43 kPa — an extension fact sheet that names no studies.
**Secondary risk window (D24):** VPD < 0.20 kPa sustained ≥ 4 h (`physics.vpd_risk_windows`), reported with H4; 0.43 kPa is
not used (it holds on 54–64 % of all rows).
**Risk window (D16):** RH > 90 % sustained ≥ 4 h on unflagged rows (`physics.risk_windows`) — the 4 h is a labelled proxy
(lower bound of the 4–6 h free-water infection period); results are always also reported for 1, 2 and 6 h.

## 4. Method specifications (one per branch)

Each branch's `RESULTS.md` reports: assumptions checked, fitted parameters, calibration, metrics table
(§2.4), failure cases, and what the next method should fix.

### 4.1 `method/01-univariate-baseline`
Per-variable bands (mean ± kσ, or empirical quantiles), optionally per regime. Alarm if any variable
leaves its band. Bonferroni correction (α/p per variable) so the joint false-alarm rate is at most α.
*Expected:* catches I1, misses I2 and I5 → reference point for H1.

### 4.2 `method/02-mahalanobis`
$$D^2(x) = (x-\hat\mu)^\top \hat\Sigma^{-1}(x-\hat\mu)$$
With known μ, Σ and Gaussian data, D² ~ χ²ₚ. With μ̂, Σ̂ estimated from n points, a new point follows
$\frac{p(n+1)(n-1)}{n(n-p)}F_{p,\,n-p}$ (≈ χ²ₚ for large n). Explanation: per-variable decomposition of D²
(e.g. via Σ̂^{-1/2}-whitened coordinates or conditional contributions).
*Checks:* condition number of Σ̂; Q–Q vs χ²ₚ; calibration.

### 4.3 `method/03-robust-mcd`
Minimum Covariance Determinant (Rousseeuw 1984; FastMCD, Rousseeuw & Van Driessen 1999): estimate μ, Σ
from the h-subset with smallest det(Σ), then reweight; consistency correction. `sklearn.covariance.MinCovDet`.
*Question:* how much do past (unlabelled) anomalies in training data inflate the classical Σ̂?

### 4.4 `method/04-pca-mspc`
Fit PCA with k components on standardised training data.
- **T²** = Σᵢ₌₁ᵏ tᵢ² / λᵢ — unusual *within* the normal correlation structure.
- **SPE** = ‖x − x̂‖² — distance *from* the structure → the correlation-break detector.
- Limits: T² from F distribution; SPE from Box's / Jackson–Mudholkar approximation.
- Contribution plots for both statistics.
- Choice of k: cross-validated reconstruction error or explained-variance criterion, decided on validation data.

### 4.5 `method/05-regime-conditional`
(a) Known regimes (D13, EDA step 5): **sun × lamps** — night, night+lamps, day, day+lamps, with sun = `Iglob` > 10 W/m²
and lamps = `AssimLight` > 0. Separate (μ_r, Σ_r); score with the regime's model. Vents, heating and screens are not
regime labels (they react to X within one step — conditioning on them would condition on the anomaly).
(b) Unknown regimes: GMM, score = −log p(x). Number of components by BIC (Bayesian Information Criterion).
*Question:* does conditioning fix the calibration failure seen in 4.2 (H2) and catch I5?

### 4.6 `method/06-residual-based`
Model dynamics, then score the residuals: e_t = x_t − x̂_{t|t−1}.
- VAR(p) with exogenous context (VARX); order by information criterion.
- Linear-Gaussian state-space model / Kalman filter: innovations are ≈ independent with known covariance S_t,
  so e_tᵀ S_t⁻¹ e_t ~ χ²ₚ restores a valid threshold.
*Question:* does whitening in time fix the false-alarm inflation caused by autocorrelation?

### 4.7 `method/07-mewma`
$$Z_t = \lambda x_t + (1-\lambda) Z_{t-1},\qquad T^2_t = Z_t^\top \Sigma_Z^{-1} Z_t,\quad \Sigma_Z \to \tfrac{\lambda}{2-\lambda}\Sigma$$
(Lowry et al., 1992), applied preferably to residuals from 4.6. MCUSUM (Crosier, 1988) as a variant.
Threshold by average run length (ARL) on clean validation data.
*Target:* I3, I4 (slow / persistent faults); detection delay.

### 4.8 `method/08-benchmarks`
Isolation Forest, Local Outlier Factor, dense autoencoder (reconstruction error ≈ nonlinear SPE).
Thresholds set empirically on validation data. Explanation via the same contribution protocol where possible.
*Purpose:* show whether white-box methods are competitive — not a production candidate.

## 5. Reproducibility

- Raw data are never modified; `data/raw/` is read-only and git-ignored. Copy used: the Kaggle mirror of the 4TU record
  (`PROJECT.md` §4.1). Integrity against the published 4TU archive (MD5 `2a0c7f3332881caef54ca8f4dc60c9a3`) is **not
  verified** (EXP-2026-10-24-002, EXP-2026-10-26-001).
- All randomness (injection, splits, models) seeded; seeds recorded in each `RESULTS.md`.
- Environment: managed with `uv`; dependencies in `pyproject.toml`, exact versions pinned in `uv.lock` (committed), Python pinned in `.python-version`.
- Each result is tagged with the protocol version it was produced under.
