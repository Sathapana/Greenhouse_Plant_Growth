# Multivariate Anomaly Detection for Greenhouse Micro-Climates

**A white-box study, from the Mahalanobis distance to a deployable detector**

Sathapana Chawananon · October 2026 · repository: [`Sathapana/Greenhouse_Plant_Growth`](https://github.com/Sathapana/Greenhouse_Plant_Growth)

<!-- report: > This is the short report. The theory behind every method — equations, derivations, full tables — is in [`FULL_REPORT.md`](FULL_REPORT.md); this report is generated from it, so both share their sections, figures and numbers. -->
<!-- full:start -->
> This is the full report: the main text is identical to [`REPORT.md`](REPORT.md); the note blocks give the governing equation
> of each method and the appendices give derivations, parameters and complete tables. `REPORT.md` is generated from this file
> by `scripts/build_report.py` — edit this file only.
<!-- full:end -->

---

## Abstract

A greenhouse climate is regulated through coupled variables: switching the lamps on heats the air and lowers its relative
humidity; opening the vents pulls temperature, humidity and CO₂ towards the outdoor values. A fault can therefore leave every
variable inside its own normal band while their *combination* is impossible — an anomaly that per-variable thresholds cannot
see. This project measures how far a strictly **white-box** approach goes in detecting such anomalies, starting from the
Mahalanobis distance and relaxing one assumption at a time, on six greenhouse compartments of the Autonomous Greenhouse
Challenge (Wageningen University & Research, 2019–2020; 5-minute data, 166 days).

Fifteen detectors from eight method families were compared under one frozen protocol: synthetic anomalies of five types injected
into held-out weeks, seven real sensor faults, calibration of the false-alarm rate, and attribution of every alarm to a variable,
all with intervals that respect the autocorrelation of the data. Multivariate models detect correlation breaks that stay inside
the per-variable bands, which univariate bands cannot (H1). The decisive step is conditioning on context — time of day, weather
and the climate set-points: a **multivariate exponentially weighted moving average (MEWMA) chart on the context residual** is in
the top group for five of six anomaly types, calibrated (1.08 % false alarms at a nominal 1 %), detects all seven real faults
and attributes 91 % of its alarms to the right variable. No black-box benchmark beats it on any anomaly type.

The evaluation was then pushed towards deployment. Never refitted, every detector fails as the season and the growers' strategies
change (7–41 % false alarms). Refitted every week on the last four weeks, the recommended detector keeps its detection but its
threshold, read from the training tail, is optimistic one week ahead (7.5 %). With thresholds taken from the previous weeks'
*out-of-sample* statistics it is near nominal on the test weeks (1.7 %), with two caveats stated as part of the result: 2.7 % over
the whole season, and a threshold that one abnormal week can inflate — enough, in one compartment, to hide the four real faults
that followed. The context regression is the robust alternative.

> [!IMPORTANT]
> **Results at a glance**
>
> | Question | Answer |
> |---|---|
> | Do multivariate models see what univariate bands miss? | Yes — correlation breaks inside the bands: detection excess −0.04 (bands) vs 0.34 (context-residual MEWMA) |
> | What makes the difference? | Conditioning on exogenous context (time of day, weather, set-points), not a more flexible density |
> | Recommended detector | MEWMA (λ = 0.2) on the context residual, exogenous set-points only — top group 5/6, 7/7 real faults, attribution 0.91 |
> | White-box vs black-box | The best black-box benchmark (autoencoder) is below the context-residual models on every anomaly type |
> | Deployment | Weekly refit + out-of-sample thresholds: 1.7 % false alarms on test weeks (2.7 % over the season); threshold fragile after one abnormal week |

---

## 1. Introduction

### 1.1 The problem: anomalies that every threshold misses

Greenhouse monitoring usually compares each variable with its own band — temperature between 15 and 30 °C, relative humidity
below 95 %, and so on. A combination of values can still be impossible: humidity high while the lamps heat the air, temperature
flat while the lamps switch on. Such **correlation-breaking states** come from sensor faults (a stuck or drifting probe, a
failed aspiration fan), actuator failures, or micro-climates favourable to fungal disease, and they are invisible to univariate
bands by construction (Figure 1).

![Figure 1](reports/figures/fig01_hidden_anomaly.png)

*Figure 1 — Schematic (synthetic data, correlation −0.6): the per-variable 99 % bands accept the red point, the 99 % Mahalanobis
ellipse does not.*

The textbook answer is the **Mahalanobis distance** (Mahalanobis, 1936), which measures how far a point lies from the centre of a multivariate
Gaussian in units of its own covariance. Its assumptions — one Gaussian regime, clean training data, independent samples —
are all violated by greenhouse data. This project relaxes them one at a time and measures what each step buys.

### 1.2 The white-box requirement

Every detector must explain each alarm in terms of the physical variables that caused it (a per-variable contribution), and
every threshold must have a stated false-alarm rate. Black-box models (isolation forest, local outlier factor, autoencoder) are
included only as benchmarks, to test whether interpretability costs detection.

### 1.3 Hypotheses

Hypotheses were stated before the corresponding experiments and are answered in §7.

| ID | Hypothesis |
|---|---|
| H1 | Correlation breaks whose values stay inside the per-variable bands are missed by univariate bands and detected by multivariate methods. |
| H2 | A single global Mahalanobis model is miscalibrated (several regimes, autocorrelation); regime conditioning and residual scoring restore calibration. |
| H3 | Splitting the score into an in-model part (Hotelling's T²) and an off-model part (squared prediction error, SPE) separates anomaly types; contributions identify the faulty variable. |
| H4 | *(exploratory)* Alarms are more frequent in physics-based disease-risk windows. |
| H5 | Context-conditioned models degrade less than global ones when trained on the past and used on the following weeks. |
| H6 | Context-conditioned models transfer better from one compartment to another. |
| H7 | Refitted weekly on past data only, the recommended detector stays calibrated and broad. |
| H8 | Thresholds from past out-of-sample statistics restore its calibration without losing breadth. |

---

## 2. Data

### 2.1 The Autonomous Greenhouse Challenge, 2nd edition

Six glasshouse compartments of 96 m² at Wageningen University & Research (Bleiswijk, the Netherlands) grew cherry tomatoes from
16 December 2019 to 30 May 2020. Five compartments were controlled remotely by AI teams, the sixth (**Reference**) by Dutch
commercial growers (Hemming et al., 2020). Every compartment logs 47,809 five-minute steps of indoor climate, actuator states,
realised set-points and resource use; an outdoor weather station logs the same grid. The data are public (CC0); the copy used
here is the Kaggle mirror of the 4TU record, not verified byte-for-byte against the original archive.

**What is measured — and what is not.** Air temperature, relative humidity (RH) and CO₂ are measured. Light and airflow are not:
there is only lamp status, a *computed* photosynthetically active radiation (PAR), and vent openings. The monitoring question was
therefore reformulated: *is the measured climate state consistent with what lamps, vents, screens, heating, set-points and
weather imply?*

- **Monitored variables X** = {air temperature, logit(RH/100), CO₂}. RH is bounded at 100 % and strongly skewed; the logit removes
  most of the skew (skewness −1.1 … −2.2 → −0.1 … −1.0).
- **Context C** = regime (sun × lamps), time of day, outdoor weather, the realised climate set-points; actuators that react to X
  within the same 5-minute step (vents, heating pipes) are excluded from the models that condition on context — conditioning on
  them would condition on the anomaly itself.

![Figure 2](reports/figures/fig02_data_week.png)

*Figure 2 — One week of the Reference compartment. Lamps and sun drive the daily cycle: lamps raise the air temperature by
1.5–2.1 °C within 30 minutes, and the regime (sun × lamps) alone explains a median 63 % of the temperature variance.*

<!-- full:start -->
> [!NOTE]
> **Humidity on the logit scale.** $h = \operatorname{logit}(RH/100) = \ln\!\big(\tfrac{RH}{100-RH}\big)$ maps the bounded
> interval (0, 100 %) to the real line, so a Gaussian model cannot put mass above 100 %.
> **Vapour-pressure deficit (VPD)** — used only for interpretation and for the disease-risk windows, never as a monitored variable
> (it is a deterministic function of temperature and RH):
> $e_s(T) = 0.6108\,\exp\!\big(\tfrac{17.27\,T}{T+237.3}\big)$ kPa (Tetens), $\mathrm{VPD} = e_s(T)\,(1 - RH/100)$.
<!-- full:end -->

### 2.2 Data quality: flag, don't delete

Faulty-looking values are exactly what the project wants to detect, so cleaning **flags** them per variable and never deletes them:
detectors are fitted on unflagged rows, and flagged rows stay in the evaluation as real faults.

- **Clock.** The logger switches from winter to summer time inside a 75-minute outage on 30 March, not at the legal time. All data
  are indexed in UTC, after locating the switch from the solar-noon fit.
- **Real faults.** Seven hard-fault events, all in the Reference compartment (16 December – 31 January): out-of-range values, a
  temperature dropout to −1 °C, and three events on two days where the controller's own humidity deficit contradicts the logged
  temperature — the logged value was not what the controller saw.
- **Not faults.** Sub-ambient CO₂ (crop uptake with closed vents), temperatures above 35 °C in May (a strategy), a CO₂ enrichment
  trial in one compartment, and the end-of-season stop of CO₂ enrichment in four compartments — all kept as normal operation.

Each compartment is modelled separately: "normal" is strategy-specific — a model borrowed from another compartment alarms 0.07–28 %
of the time instead of 1 %.

---

## 3. Evaluation design

There are no anomaly labels. The evaluation rests on five pillars, frozen as **`protocol-v1`** before any method was run.

1. **Calibration under the null** — on clean held-out data, does the alarm rate match the nominal α = 1 %?
2. **Synthetic anomalies** injected into held-out weeks, five types, fixed seeds — every method faces the same events (Figure 4).
3. **Real sensor faults** — the seven Reference events.
4. **Disease-risk windows** as weak, exploratory labels (H4): RH > 90 % for at least 4 h.
5. **Interior check** — detection away from the edges of injected events (below).

### 3.1 Splits

A chronological split (train on the first 60 %) confounds calibration with seasonal drift: clean late-spring data exceed
winter-trained bands 2–27 % of the time. The main protocol therefore uses a **blocked split**: consecutive 7-day blocks in the
pattern train · train · train · validation · test, with a one-day buffer around held-out blocks (the anomaly decorrelates within
about 4 hours). The chronological split, transfer between compartments and weekly refits are run separately as robustness and
deployment checks (§6, Figure 3).

![Figure 3](reports/figures/fig03_split_timeline.png)

*Figure 3 — Blocked split (main protocol), chronological split, and the past-only weekly refits of §6.*

### 3.2 Injected anomalies

| Code | Type | Construction | Magnitudes |
|---|---|---|---|
| I1 | Spike | add ±k·σ to one variable for 1–3 steps | k = 2, 3, 4, 6 |
| I2 | Correlation break | replace 3 h of one variable by the same variable at the same clock time on another day in the same regime | minimum break 0.5–2 σ |
| I3 | Stuck sensor | hold one variable at its last value | 1, 3, 6, 12 h |
| I4 | Drift | add a linear ramp to ±k·σ over 24 h | k = 1–4 |
| I5 | Context swap | replace a night segment by the opposite lamp state at the same clock time | 1, 3 h |

I2 is the "hidden anomaly" of H1: the injected values come from real data of the same variable, so they usually stay inside its
band. Results are reported separately for the **in-band** I2 events (no injected value outside the training 99 % band).

![Figure 4](reports/figures/fig04_injection_types.png)

*Figure 4 — One injected event of each type (blue) over the clean series (grey).*

### 3.3 Metrics

- **False-alarm rate** on clean test rows, pooled over compartments, with a 95 % interval from a **block bootstrap** that resamples
  whole (compartment, week) clusters — alarms come in runs, so rows are far from independent (effective sample size 1–10 % of the
  row count; i.i.d. intervals would be about ten times too narrow).
- **Detection excess** — the share of events detected minus the share detected *in the same windows on clean data* (the null
  control), so chance alarms in long windows are not counted as detections.
- **Interior check** — spliced and stepped injections create jumps at their edges that one-step change detectors react to. For
  events longer than 30 minutes, detection is also counted only *inside* the event (15 minutes away from both edges); I2–I5 results
  use this interior excess.
- **Attribution** — for detected single-variable events, is the variable with the largest contribution the injected one?
- **Notifications per day** — runs of consecutive alarms per day, what a grower would receive.

A detector is in the **top group** of a category when its 95 % interval overlaps the best detector's interval.

<!-- full:start -->
> [!NOTE]
> **Block bootstrap.** With rows grouped into clusters $g$ (compartment × week), a rate $\hat r = \sum_g s_g / \sum_g n_g$ is
> resampled by drawing $G$ clusters with replacement, $B = 2000$ times; the 2.5 % and 97.5 % quantiles of the resampled rates
> give the interval (Künsch, 1989, for the block idea). **Interior excess** of a type:
> $\overline{d^{\mathrm{int}}} - \overline{n^{\mathrm{int}}}$, the mean over events of an interior alarm on the injected copy minus
> the same on the clean copy, with an event bootstrap interval. Details: Appendix E.
<!-- full:end -->

### 3.4 Process discipline

The protocol was frozen (tag `protocol-v1`) before the first method branch was created; every method lives on its own Git branch
and was merged back only after evaluation; the primary variant of each branch was declared before its results were seen. Every
choice is logged with its rationale and the alternatives rejected (decisions D1–D32 in `PROGRESS.md`), every experiment in an
append-only lab book with a falsifiable hypothesis (`LABBOOK.md`), and negative results are kept.

---

## 4. Methods

![Figure 5](reports/figures/fig05_method_ladder.png)

*Figure 5 — The method ladder.*

| # | Family | Detectors (code) | Score | Threshold | Explanation |
|---|---|---|---|---|---|
| 01 | Univariate bands | G | max over variables of the Gaussian tail | Bonferroni, α/3 | the variable out of band |
| 02 | Mahalanobis distance | M | D² of X | finite-sample F limit | reconstruction-based contribution (RBC) |
| 03 | Robust Mahalanobis | R75 | D² with the minimum covariance determinant (MCD) estimate | F limit | RBC |
| 04 | PCA-based process control | P\* | Hotelling's T² + SPE | F / Box limits, Bonferroni | RBC of the dominating statistic |
| 05 | Regime-conditional | Ra, Rc, GMM | D² per regime (Ra); D² of the residual of a context regression (Rc) | empirical training tail | RBC |
| 06 | Residual-based | S, V, Kalman | D² of the static context residual with set-points (S); one-step VARX innovation (V) | empirical training tail | RBC |
| 07 | Control charts | E (λ = 0.05), E-0.2, MCUSUM | MEWMA T² of the chart vector on S | empirical training tail | RBC on the chart vector |
| 08 | Black-box benchmarks | IF-C, LOF, AE-C | isolation forest, local outlier factor, autoencoder (X + context) | empirical tail | occlusion / RBC |

Three combinations (Bonferroni maximum of two or three tail scores) complete the 15 candidates of the final comparison.
Context-conditioned models use regime dummies, the first two harmonics of the hour of day, instantaneous weather and — for S, V
and E — the realised climate set-points.

<!-- full:start -->
> [!NOTE]
> **Mahalanobis distance (02).** $D^2(x) = (x-\hat\mu)^\top \hat\Sigma^{-1} (x-\hat\mu)$. Under a Gaussian model with known
> $\mu, \Sigma$, $D^2 \sim \chi^2_p$; with $\hat\mu, \hat\Sigma$ estimated from $n$ points a new point follows
> $\tfrac{p(n+1)(n-1)}{n(n-p)} F_{p,\,n-p}$ (Appendix B.1).

> [!NOTE]
> **Robust covariance (03).** The MCD estimator keeps the subset of $h$ rows (here $h = 0.75\,n$) whose covariance has the smallest
> determinant, then reweights (Rousseeuw, 1984; Rousseeuw & Van Driessen, 1999). It protects $\hat\Sigma$ against outlying
> training rows — if "normal" is one ellipse with contamination (Appendix B.2).

> [!NOTE]
> **PCA-based statistical process control (04).** With $k$ principal components of the standardised data,
> $T^2 = \sum_{i=1}^{k} t_i^2/\lambda_i$ measures distance *inside* the component subspace and
> $\mathrm{SPE} = \lVert z - P_k P_k^\top z\rVert^2$ the distance *from* it (Jackson & Mudholkar, 1979; Box, 1954) (Appendix B.3).

> [!NOTE]
> **Reconstruction-based contribution (RBC).** $\mathrm{RBC}_j = (\hat\Sigma^{-1} d)_j^2 / (\hat\Sigma^{-1})_{jj}$ with
> $d = x - \hat\mu$: the drop in $D^2$ when variable $j$ is replaced by its best reconstruction from the others (Alcalá & Qin,
> 2009). It is non-negative, $\chi^2_1$ under the model, and reads on the same scale for every variable (Appendix B.4).

> [!NOTE]
> **Context regression and static residual (05, 06).** $x_t = B^\top f(c_t) + e_t$, with $f$ the regime dummies, hour-of-day
> harmonics, weather and (for S) set-points, fitted by least squares; the score is the empirical tail probability of
> $e_t^\top \hat\Sigma_e^{-1} e_t$ on the training rows, reported as $-\log_{10} p$. **VARX** adds lagged X,
> $x_t = \sum_{i=1}^{p} A_i x_{t-i} + B^\top f(c_t) + e_t$, with $p$ chosen by the Bayesian information criterion (BIC;
> Schwarz, 1978) — its residual is a one-step-ahead innovation (Appendix B.6).

> [!NOTE]
> **MEWMA chart (07).** $Z_t = \lambda e_t + (1-\lambda) Z_{t-1}$, $T^2_t = Z_t^\top \Sigma_Z^{-1} Z_t$ (Lowry et al., 1992). The
> textbook $\Sigma_Z = \tfrac{\lambda}{2-\lambda}\Sigma_e$ assumes independent residuals; the context residuals have lag-1
> autocorrelation ≈ 0.9, so $\Sigma_Z$ is estimated from the training chart vectors (the textbook value is off by 10³–10⁵ in
> determinant). The chart accumulates small persistent deviations — stuck sensors and drifts (Appendix B.7).
<!-- full:end -->

---

## 5. Results under the main protocol

### 5.1 Calibration (H2)

![Figure 6](reports/figures/fig06_calibration.png)

*Figure 6 — Pooled false-alarm rate on clean test weeks at a nominal 1 %, with 95 % cluster intervals.*

Thirteen of fifteen detectors are calibrated. The global Mahalanobis model is calibrated under the blocked split (0.51 %) — its
test D² even lies *below* χ²₃ <!-- full:start -->(Figure A1)<!-- full:end --><!-- report: (Figure A1 in the full report) -->: the global covariance mixes all regimes and weeks, so it is wide, which costs
sensitivity rather than calibration. The two miscalibrated detectors are instructive:

- **Regime labels alone break calibration** (per-regime Gaussian, 1.91 %): within a regime the tails are heavier than Gaussian.
- **The robust estimator rejects normal operation** (robust MCD, 2.51 %): it discards 10–16 % of the training rows, concentrated
  in sunny spring middays — "normal" is a mixture of regimes, not one ellipse with contamination.

Conditioning on continuous context with an empirical tail is calibrated (context regression 0.84 %, static residual 1.23 %). χ²
limits fail through heavy tails, not autocorrelation (whitened VARX innovations under χ²: 4.6 %). **H2 is mostly refuted and
reframed**: the real calibration risk is temporal — strategy changes such as the end-of-season wind-down — which §6 measures.

### 5.2 Detection by anomaly type (H1)

![Figure 7](reports/figures/fig07_detection_heatmap.png)

*Figure 7 — Detection excess by anomaly type; boxed cells are in the top group.*

- **H1 is supported.** On correlation breaks that stay inside the bands, univariate bands detect nothing beyond chance (−0.04,
  interval −0.06 to −0.02), the global Mahalanobis model a little (0.08), the context regression 0.17, the static residual 0.33
  and the context-residual MEWMA 0.34.
- **Detectors specialise.** The one-step VARX innovation is the best spike detector (0.92) but blind to persistent states; the
  slow MEWMA (λ = 0.05) is the best for stuck sensors and drifts (0.24, 0.69) but misses spikes; the static residual is the best
  state detector (correlation breaks, context swaps).
- **The context-residual MEWMA (λ = 0.2)** is the only detector in the top group for five of six types — all but isolated spikes.
- **Combinations do not dominate**: splitting α between components costs each its marginal detections.

### 5.3 Attribution (H3)

At three monitored variables there is no low-dimensional structure (cross-validation keeps one principal component; the condition
number of the correlation matrix is at most 9.3), so splitting the score into T² and SPE does not separate anomaly types: SPE
dominates spikes and drifts as often as correlation breaks. **The split is refuted; attribution is supported**: reconstruction-based
contributions name the injected variable in 86–91 % of detected events for the Mahalanobis, residual and chart models.

### 5.4 White-box versus black-box

The isolation forest on X and context is nearly blind (0/7 real faults, interior excess ≈ 0): its splits are drawn inside the
training range and diluted over many context features. The autoencoder is the best benchmark (7/7 real faults) but sits below the
context-residual models on every anomaly type. Interpretability cost nothing here.

### 5.5 A real fault, explained

![Figure 8](reports/figures/fig08_real_fault_explained.png)

*Figure 8 — The temperature reading of the Reference compartment drops to −1 °C on 30 January 2020; the heating reacts. The
context-residual MEWMA alarms within minutes and attributes the alarm to air temperature.*

### 5.6 Disease-risk windows (H4, exploratory)

![Figure 9](reports/figures/fig09_risk_windows.png)

*Figure 9 — Alarm rate inside vs outside windows of RH > 90 % sustained for at least 4 hours.*

The risk window uses the sourced grey-mould condition RH > 90 % (Baptista et al., 2011, 2012; Quesada-Ocampo, 2018); the
4-hour duration is a labelled proxy. **H4 is not supported.** No detector alarms more often in the risk windows (all intervals include or lie below 1), and the result
holds for windows of 1–6 hours and for a stricter VPD < 0.2 kPa definition (Prenger & Ling, n.d.). Humid nights are normal operation in these
compartments, and context models — rightly — do not flag them. Without disease records this is association only.

### 5.7 Two checks on the recommendation

- **Set-point leakage.** Synthetic injection changes X but not the context; a set-point computed by the controller *from* X would
  still reflect the true climate in a test, and follow a faulty sensor in reality. A response test (do lagged X explain each
  set-point beyond schedule, weather and its own past?) found feedback in 2 of 55 compartment × set-point pairs (Automatoes'
  minimum window position, Digilog's CO₂ set-point). Dropping them changes little (+0.02 on correlation breaks), and the
  recommended detector uses **exogenous set-points only** (code E-0.2-exo: 1.08 %, 7/7, top group 5/6).
- **Selection on the test data.** λ = 0.2 was chosen after seeing the test results of 15 candidates (validation was distorted by
  the end-of-season wind-down). Its reported levels are therefore optimistic. The *choice* is stable: re-applying the written
  selection rule to 2,000 bootstrap resamples of test weeks, events and real faults picks it 98 % of the time.

---

## 6. From evaluation to deployment

The blocked split fits each model on weeks that *surround* its test weeks — interpolation within one season. A deployed detector
can only learn from the past. Four checks measure the distance between the two.

### 6.1 Never refitted (H5) and borrowed from another compartment (H6)

Trained on 30 December – 23 March and tested on 26 April – 29 May, every detector is miscalibrated: 7.3 % (VARX innovation) to
40.6 % (context-residual MEWMA) at a nominal 1 %. **H5 is refuted for the state models**: the context models alarm *more* than the
global ones — they explain more of the winter variance, so their narrow residual distribution is left fastest when lamps stop
after March and strategies change. Fitted on one compartment and used on another, the global models stay near 1.6–2.5 %, the
context models at 11–37 % (Figure 10); **H6 is only partly supported** — the context regression keeps the most detection, but
the recommended detector does not transfer.

![Figure 10](reports/figures/fig10_transfer.png)

*Figure 10 — False-alarm rate when fitted on one compartment (rows) and used on another (columns); diagonal = own compartment.*

### 6.2 Refitted every week (H7)

The realistic deployment refits every week on the last four weeks and scores only the following week. Set-points that are almost
constant in a four-week window (one value on ≥ 99 % of its rows) are dropped from that week's model: a constant column is
collinear with the intercept, and a later step in it would create a spurious prediction jump.

Weekly refitting removes most of the collapse (context-residual MEWMA 40.6 → 7.5 %) and keeps the detection profile (top group in
5 of 6 types). It does not restore calibration: **H7 is refuted**. The threshold is read from the residual tail of the very rows
the model was fitted on, and residuals one week ahead are wider — in four compartments the 1 % level of the next week lies beyond
the largest score of the training window, so no training-tail threshold can be calibrated. Longer windows help the context
models (5.2 % with all past weeks) but none reaches 1 % <!-- full:start -->(Figure A3)<!-- full:end --><!-- report: (Figure A3 in the full report) -->.

### 6.3 Out-of-sample thresholds (H8)

The fix follows from the mechanism: set each week's threshold to the 99th percentile of the detector's statistic on the
**previous four weeks, each scored by its own past-only model** — scores the model had never been fitted on.

![Figure 11](reports/figures/fig11_deployment_calibration.png)

*Figure 11 — False-alarm rate under four ways of fitting and thresholding. Blocked and weekly-refit settings are compared on the
same test weeks.*

![Figure 12](reports/figures/fig12_weekly_deployment.png)

*Figure 12 — The recommended detector week by week (median over compartments).*

**H8 is supported as declared**: on the test weeks the context-residual MEWMA alarms 1.73 % (0.62–3.08) and stays in the top
group for five of six types, at a modest detection cost (correlation breaks 0.38 → 0.33, drifts 0.67 → 0.51). Two caveats are part
of the result:

- **Over the whole season it alarms 2.7 %** (1.73–3.98), about three notifications a week, concentrated in the weeks of strategy
  changes (early March, May); February is near zero.
- **The threshold is fragile after one abnormal week.** In the Reference compartment the week of 19 January produced extreme
  out-of-sample statistics; the next threshold rose a hundred-fold <!-- full:start -->(Figure A2)<!-- full:end --><!-- report: (Figure A2 in the full report) -->, and the four real faults of 28–31 January
  — far above the normal level but below that threshold — were missed. A quantile of recent weeks is raised by the very anomalies
  it should catch.

The **context regression** passes the same test (0.58 % on the test weeks, 2.1 % over the season, top group 4/6) and still
catches the four real faults: it is the robust alternative.

### 6.4 Headline

> In deployment — refitted every week on the last four weeks and alarmed against a threshold taken from the previous four weeks'
> out-of-sample statistics — the context-residual MEWMA is near the nominal false-alarm rate on the test weeks (1.7 % at α = 1 %)
> and keeps its detection breadth (top group in 5 of 6 anomaly types). It still alarms 2.7 % over the whole season, and its
> threshold is fragile after a single abnormal week. The context regression is the robust alternative.

---

## 7. Discussion

### 7.1 Verdicts

| | Verdict |
|---|---|
| H1 | **Supported** — multivariate models detect in-band correlation breaks; univariate bands do not. |
| H2 | **Mostly refuted, reframed** — the global model is calibrated under the blocked split; regime labels alone break calibration; continuous context with an empirical tail is calibrated; the real risk is temporal. |
| H3 | **Split refuted, attribution supported** — no T²/SPE separation at p = 3; contributions name the right variable 86–91 % of the time. |
| H4 | **Not supported** (exploratory) — no association between alarms and disease-risk windows. |
| H5 | **Refuted for the state models** — only the one-step innovation degrades less than the global models. |
| H6 | **Partly supported** — not for the recommended detector. |
| H7 | **Refuted** — weekly refit keeps detection, not calibration. |
| H8 | **Supported as declared** — with the two caveats of §6.3. |

### 7.2 What the project learned

1. **"Normal" is conditional.** The information is in X *given* exogenous context; most of the work is choosing that context and
   excluding feedback variables.
2. **Calibrate on the statistic's own tail.** Gaussian limits (χ², F, the textbook MEWMA covariance) fail on these residuals.
3. **Detectors specialise.** One-step innovations see changes, static residuals see states, accumulating charts see persistence —
   an evaluation must be able to tell them apart (the interior check).
4. **White-box was not a handicap.**
5. **Check every context column for feedback** before trusting a synthetic test.
6. **Interpolation is not extrapolation.** The models that win within the season are the most specific to it.
7. **A threshold is part of the model.** Refitting fixes the model, not its calibration; only a threshold estimated on out-of-sample
   statistics is calibrated in deployment — and that estimator must itself be robust.

---

## 8. Limits and perspectives

**Limits.**

- One season, one crop, six compartments; the anomalies are mostly synthetic; the seven real faults are all in one compartment.
- The recommended detector was selected on the test data — its levels are optimistic.
- The deployment checks lose the first test week and three real faults (no past model yet); their numbers rest on three test weeks.
- The feedback test of the set-points is weak against purely contemporaneous feedback.
- H4 has no disease records, and its 4-hour duration is a labelled proxy (the sourced literature gives RH > 90 %, not a duration).

**Perspectives.**

- **Confirmatory test on unseen data.** Freeze the deployment setting (detector, λ, α, context columns, refit and threshold rules)
  in a tag *before* downloading another edition of the challenge — the 2018 edition (cucumber, same facility) is the closest — write
  down relative predictions, and evaluate once.
- **A robust out-of-sample threshold** (for example the median of the weekly 99th percentiles) to stop one abnormal week from
  raising the next threshold — to be tested with the confirmatory test, not tuned on these data.
- **Disease labels.** H4 can only become a validation with records of infection or of grower interventions.

---

## 9. Reproducibility

| Item | Where |
|---|---|
| Framing, hypotheses, outcome | `PROJECT.md` |
| Frozen protocol, method specifications | `METHODOLOGY.md` (tag `protocol-v1`) |
| Decision log D1–D32, status | `PROGRESS.md` |
| Experiment log (28 entries) | `LABBOOK.md` |
| Variables, units, roles, cleaning rules | `data/DATA_DICTIONARY.md` |
| Package (loading, cleaning, features, splits, injection, metrics, detectors, walk-forward) | `src/greenhouse_ad/` (113 tests) |
| Analysis notebooks | `notebooks/00_eda/` … `notebooks/10_robustness/`; figures: `notebooks/11_report-figures/` |
| Per-method and robustness results | `reports/<method>/RESULTS.md`, `reports/final-comparison/`, `reports/robustness/` |

```bash
uv sync                      # Python 3.12 environment from uv.lock
uv run pytest                # test suite
uv run jupyter lab           # notebooks; raw data in data/raw/ (one folder per compartment + Weather/)
python scripts/build_report.py   # regenerate REPORT.md from FULL_REPORT.md
```

**Data.** Hemming et al. (2020), CC0; copy used: the Kaggle mirror `piantic/autonomous-greenhouse-challengeagc-2nd-2019`, not
verified against the 4TU archive. Raw data are never modified; all randomness is seeded.

---

## References

- Alcalá, C. F. & Qin, S. J. (2009). Reconstruction-based contribution for process monitoring. *Automatica* 45(7), 1593–1600.
- Baptista, F. J., Bailey, B. J. & Meneses, J. F. (2011). Development of a warning system for controlling *Botrytis cinerea* in unheated tomato greenhouses. *Acta Horticulturae* 893, 1263–1269.
- Baptista, F. J., Bailey, B. J. & Meneses, J. F. (2012). Effect of nocturnal ventilation on the occurrence of *Botrytis cinerea* in Mediterranean unheated tomato greenhouses. *Crop Protection* 32, 144–149.
- Box, G. E. P. (1954). Some theorems on quadratic forms applied in the study of analysis of variance problems, I. *Annals of Mathematical Statistics* 25(2), 290–302.
- Breunig, M. M., Kriegel, H.-P., Ng, R. T. & Sander, J. (2000). LOF: identifying density-based local outliers. *Proc. ACM SIGMOD*, 93–104.
- Crosier, R. B. (1988). Multivariate generalizations of cumulative sum quality-control schemes. *Technometrics* 30(3), 291–303.
- Hemming, S., de Zwart, H. F., Elings, A., Petropoulou, A. & Righini, I. (2020). *Autonomous Greenhouse Challenge, Second Edition (2019)* (Version 2) [Dataset]. 4TU.ResearchData. https://doi.org/10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7
- Jackson, J. E. & Mudholkar, G. S. (1979). Control procedures for residuals associated with principal component analysis. *Technometrics* 21(3), 341–349.
- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *Annals of Statistics* 17(3), 1217–1241.
- Liu, F. T., Ting, K. M. & Zhou, Z.-H. (2008). Isolation forest. *Proc. IEEE ICDM*, 413–422.
- Lowry, C. A., Woodall, W. H., Champ, C. W. & Rigdon, S. E. (1992). A multivariate exponentially weighted moving average control chart. *Technometrics* 34(1), 46–53.
- Mardia, K. V. (1970). Measures of multivariate skewness and kurtosis with applications. *Biometrika* 57(3), 519–530.
- Mahalanobis, P. C. (1936). On the generalised distance in statistics. *Proceedings of the National Institute of Sciences of India* 2(1), 49–55.
- Prenger, J. J. & Ling, P. P. (n.d.). *Greenhouse Condensation Control: Understanding and Using Vapor Pressure Deficit (VPD)*. Fact Sheet AEX-804-01, Ohio State University Extension.
- Quesada-Ocampo, L. (2018, rev. 2023). *Botrytis gray mold of tomato*. NC State Extension.
- Rousseeuw, P. J. (1984). Least median of squares regression. *Journal of the American Statistical Association* 79(388), 871–880.
- Rousseeuw, P. J. & Van Driessen, K. (1999). A fast algorithm for the minimum covariance determinant estimator. *Technometrics* 41(3), 212–223.
- Schwarz, G. (1978). Estimating the dimension of a model. *Annals of Statistics* 6(2), 461–464.
- Tetens, O. (1930). Über einige meteorologische Begriffe. *Zeitschrift für Geophysik* 6, 297–309.

<!-- full:start -->
---

# Appendices

## Appendix A — Data and cleaning

**Files used.** `<compartment>/GreenhouseClimate.csv` (5-minute indoor climate, actuators, set-points) and `Weather/Weather.csv`
(5-minute outdoor weather), for the six compartments Reference, AICU, Automatoes, Digilog, IUACAAS and TheAutomators. The other
files (root zone, resources, crop parameters, production, lab analyses, fruit quality) are outside the scope.

**Roles.**

| Role | Columns |
|---|---|
| Monitored X | `Tair` (°C), `Rhair` → logit(RH/100), `CO2air` (ppm) |
| Regime | sun = global radiation `Iglob` > 10 W/m²; lamps = `AssimLight` > 0 → night, night + lamps, day, day + lamps |
| Context (residual models) | regime dummies, hour-of-day harmonics 1–2 (UTC), 10 weather columns, 11 realised set-points `*_vip` (exogenous ones only in the recommended detector) |
| Feedback (excluded) | vents `VentLee`/`Ventwind`, heating pipes `PipeLow`/`PipeGrow`, screens — they react to X within one step |
| Cross-check only | `HumDef` — the controller's humidity deficit, equal to the value recomputed from the logged T and RH to ±0.07 g/m³ in every AI compartment; disagreement marks a real fault |

**Quality-control reasons** (flags, never deletions): missing (59 rows of shared outages); out of range (RH ∉ (0, 100], CO₂ ≤ 0,
T ∉ [0, 50] °C); glitch (> 5 °C or > 25 % RH from a centred 7-step median); humidity-deficit mismatch (> 0.5 g/m³, ≈ 7× the largest
rounding residual); a ±2-step halo around every hard fault; CO₂ sensor ceiling at 2,000 ppm (censored); one-sample CO₂ spikes
(dosing plumes, suspect). Hard faults occur only in the Reference compartment: 7 events, 109 rows including the halo.

**Fit mask.** Models are fitted on unflagged training rows after the start-up weeks (before 30 December 23:00 UTC the young crop and
low humidity are atypical and would widen $\hat\Sigma$ by up to 1.85× in one direction).

## Appendix B — Methods: derivations

### B.1 Mahalanobis distance and its limits

For $x \sim \mathcal N_p(\mu, \Sigma)$, $\Sigma^{-1/2}(x-\mu) \sim \mathcal N_p(0, I)$, so
$D^2 = (x-\mu)^\top\Sigma^{-1}(x-\mu) = \lVert \Sigma^{-1/2}(x-\mu)\rVert^2 \sim \chi^2_p$. With the sample mean and covariance of
$n$ training points, a *new* independent point satisfies

$$\frac{n(n-p)}{p(n+1)(n-1)}\,(x-\hat\mu)^\top \hat\Sigma^{-1}(x-\hat\mu) \sim F_{p,\,n-p},$$

which tends to $\chi^2_p$ as $n \to \infty$; at $n \approx 23{,}000$ the two 1 % limits differ in the third decimal (11.349 vs
11.345). Diagnostics used: the condition number of the correlation matrix (≤ 7.9), Mardia's multivariate kurtosis $b_2$
(14.2–18.4 against 15 for a Gaussian with $p = 3$; Mardia, 1970), and the Q–Q plot of $D^2$ against $\chi^2_3$ (Figure A1).

![Figure A1](reports/figures/figA1_qq_mahalanobis.png)

*Figure A1 — Test D² below χ²₃ in every compartment: the global covariance is wider than any test week needs.*

### B.2 Minimum covariance determinant

The MCD estimator searches the $h$-subset of rows whose sample covariance has minimal determinant (FastMCD: concentration steps
from many random starts), applies a consistency factor so that the estimate is unbiased at the Gaussian, then reweights: rows with
$D^2 > \chi^2_{p,\,0.975}$ under the raw estimate are dropped and $\hat\mu, \hat\Sigma$ recomputed. With $h = 0.75\,n$ the breakdown
point is 25 %. On these data it discarded 10–16 % of the training rows, concentrated in sunny spring middays — the mixture
structure that the conditional models capture.

### B.3 PCA-based monitoring: T² and SPE

With standardised data $z$, loadings $P_k$ and eigenvalues $\lambda_1 \ge \dots \ge \lambda_p$:

- $T^2 = z^\top P_k \Lambda_k^{-1} P_k^\top z$, limit $\tfrac{k(n+1)(n-1)}{n(n-k)} F_{k,\,n-k}(1-\alpha)$;
- $\mathrm{SPE} = \lVert (I - P_kP_k^\top) z\rVert^2$, approximated by $g\,\chi^2_h$ with $g = \theta_2/\theta_1$,
  $h = \theta_1^2/\theta_2$, $\theta_i = \sum_{j>k} \lambda_j^{\,i}$ (Box, 1954); the Jackson–Mudholkar normal approximation agrees
  within 0.3–4.3 % for $k = 2$.

$k$ was chosen by element-wise cross-validated reconstruction error (PRESS): $k = 1$ in every compartment. With $k = p - 1 = 2$ the
residual space is one-dimensional and the SPE contributions are tied, so attribution is impossible for that statistic.

### B.4 Reconstruction-based contribution

Replace variable $j$ by $x_j - f\,\xi_j$ and minimise $D^2$ over $f$:
$\min_f (d - f\xi_j)^\top \Sigma^{-1} (d - f\xi_j)$ gives $f^* = \xi_j^\top\Sigma^{-1}d / \xi_j^\top\Sigma^{-1}\xi_j$ and a drop

$$\mathrm{RBC}_j = D^2(d) - D^2(d - f^*\xi_j) = \frac{(\xi_j^\top \Sigma^{-1} d)^2}{\xi_j^\top \Sigma^{-1}\xi_j} = \frac{(\Sigma^{-1}d)_j^2}{(\Sigma^{-1})_{jj}}.$$

Under the model $\mathrm{RBC}_j \sim \chi^2_1$ for each $j$. Unlike a whitened or partial decomposition, the contributions do not sum
to $D^2$ but are never negative and are comparable across variables; on these data the three decompositions gave nearly the same
top-1 attribution accuracy (RBC 0.86, whitened 0.85, partial 0.86 on the same events).

### B.5 Regime models and Gaussian mixtures

Per-regime Gaussian (Ra): $\hat\mu_r, \hat\Sigma_r$ per sun × lamps regime; score $D^2_r$ with the row's regime; regimes with too few
rows fall back to the global model. Gaussian mixture: $p(x) = \sum_k \pi_k\,\mathcal N(x; \mu_k, \Sigma_k)$ fitted by EM, $K$ from 1 to
24 by BIC $= -2\ln \hat L + m \ln n$; score $-\log p(x)$ with an empirical tail. BIC chose 19–24 components — a flexible density, not
interpretable regimes — and the result was miscalibrated (2.5 %).

### B.6 Residual models

**Static context residual.** $x_t = B^\top f(c_t) + e_t$, $\hat B = (F^\top F)^{-1}F^\top X$ on training rows; score
$-\log_{10} \hat p$ with $\hat p = (1 + \#\{D^2_{\text{train}} \ge D^2_t\})/(n+1)$, the empirical tail of $D^2 = e_t^\top\hat\Sigma_e^{-1}e_t$.

**VARX.** $x_t = c + \sum_{i=1}^{p} A_i x_{t-i} + B^\top f(c_t) + e_t$, $p \in \{1, 2, 3, 6, 12\}$ by BIC (chosen: 6). Its residual is
a one-step-ahead innovation, approximately white: it reacts to *changes* (a spike, the edge of a stuck segment) and returns to normal
once the new state persists.

**Kalman local level.** $x_t = \mu_t + \varepsilon_t$, $\mu_t = \mu_{t-1} + \eta_t$; innovations $v_t$ with covariance $S_t$ give
$v_t^\top S_t^{-1} v_t \sim \chi^2_p$ under the model.

### B.7 MEWMA and MCUSUM

For independent residuals with covariance $\Sigma_e$, $\operatorname{Cov}(Z_t) \to \tfrac{\lambda}{2-\lambda}\Sigma_e$. With lag-1
autocorrelation $\rho$ per component (AR(1) residuals), $\operatorname{Var}(Z_t)$ grows by $\tfrac{1+(1-\lambda)\rho}{1-(1-\lambda)\rho}$, which
for $\rho \approx 0.9$, $\lambda = 0.05$ is about 13 per dimension — hence $\Sigma_Z$ is estimated from the chart vectors on the
training rows (determinant ratio 10³–10⁵). Smaller λ means longer memory — an effective window of about $(2-\lambda)/\lambda$ steps: 39 steps (≈ 3 h 15 min) for
λ = 0.05, 9 steps (≈ 45 min) for λ = 0.2. MCUSUM (Crosier, 1988): $S_t = (S_{t-1} + w_t)\max(0, 1 - k/C_t)$ with $C_t = \lVert S_{t-1} + w_t\rVert$; on
autocorrelated residuals it never resets and alarmed 38–73 % of the time.

### B.8 Black-box benchmarks

Isolation forest (200 trees; Liu et al., 2008): score from the mean path length; splits are drawn inside the training range, so
values beyond it saturate. Local outlier factor ($k = 20$; Breunig et al., 2000) on a 10,000-row subsample. Autoencoder: a
32–4–32 tanh multilayer perceptron reproducing the standardised features; score $D^2$ of the reconstruction error of X with its
training covariance — a nonlinear SPE — explained by RBC. Thresholds: empirical validation tail.

## Appendix C — Injection parameters

σ is the training standard deviation of the variable in its compartment. One injected copy of the test set per compartment × type ×
magnitude, at most 20 events per copy, at least 12 h apart, only on clean test rows; seeds `copy_seed(compartment, kind, magnitude)`
from base 0. An event counts as detected if an alarm falls in [start, end + 1 h]; the interior window is [start + 15 min,
end − 15 min] for events longer than 30 minutes. I2 donors: same clock time ±1–14 days, regime agreement ≥ 90 %, clean rows only;
the share of injected I2 values outside the training 99 % band is 0.3 / 4.9 / 12.6 / 17.2 % for the four magnitudes.

## Appendix D — Full results (main protocol, α = 1 %)

| Detector | Test rate % (95 % CI) | Notif./day | Real faults | I1 | in-band I2 | I3 | I4 | I5 | Mean PR-AUC | Attribution |
|---|---|---|---|---|---|---|---|---|---|---|
| G | 0.62 (0.26–1.03) | 0.76 | 6/7 | 0.64 | −0.04 | −0.01 | 0.40 | −0.07 | 0.34 | 0.90 |
| M | 0.51 (0.22–0.90) | 0.60 | 6/7 | 0.72 | 0.08 | 0.02 | 0.47 | −0.06 | 0.39 | 0.86 |
| R75 | 2.51 (1.36–3.81) | 2.20 | 6/7 | 0.74 | 0.11 | −0.02 | 0.38 | −0.08 | 0.39 | 0.81 |
| P\* | 0.51 (0.15–0.96) | 0.69 | 6/7 | 0.55 | 0.01 | −0.01 | 0.33 | −0.09 | 0.32 | 0.75 |
| Ra | 1.91 (1.16–2.76) | 1.69 | 7/7 | 0.77 | 0.08 | 0.07 | 0.32 | 0.38 | 0.43 | 0.79 |
| Rc | 0.84 (0.38–1.40) | 0.99 | 7/7 | 0.83 | 0.17 | 0.10 | 0.47 | 0.17 | 0.49 | 0.90 |
| S | 1.23 (0.74–1.76) | 1.34 | 7/7 | 0.85 | 0.33 | 0.15 | 0.38 | 0.51 | 0.57 | 0.86 |
| V | 0.92 (0.57–1.33) | 2.25 | 6/7 | 0.92 | 0.01 | −0.06 | 0.04 | −0.01 | 0.27 | 0.87 |
| E | 1.31 (0.67–2.00) | 0.18 | 4/7 | 0.08 | 0.21 | 0.24 | 0.69 | 0.31 | 0.33 | 0.87 |
| E-0.2 | 1.07 (0.48–1.76) | 0.27 | 7/7 | 0.42 | 0.34 | 0.24 | 0.64 | 0.50 | 0.45 | 0.91 |
| IF-C | 0.77 (0.16–1.57) | 0.35 | 0/7 | 0.01 | 0.01 | 0.00 | 0.06 | 0.00 | 0.18 | 0.56 |
| AE-C | 0.76 (0.21–1.49) | 0.81 | 7/7 | 0.71 | 0.11 | 0.09 | 0.46 | 0.15 | 0.49 | 0.89 |
| K-SE | 0.87 (0.41–1.44) | 0.72 | 7/7 | 0.83 | 0.26 | 0.16 | 0.45 | 0.43 | 0.56 | 0.89 |
| K-VE | 1.20 (0.65–1.82) | 1.28 | 7/7 | 0.93 | 0.14 | 0.14 | 0.42 | 0.20 | 0.37 | 0.91 |
| K-SVE | 1.10 (0.60–1.66) | 1.09 | 7/7 | 0.92 | 0.18 | 0.14 | 0.41 | 0.30 | 0.47 | 0.91 |

I1: excess over the null on the whole event window; I2–I5: interior excess. PR-AUC: area under the precision–recall curve,
point-wise, mean over types and magnitudes. Sources: `reports/final-comparison/RESULTS.md`; per method: `reports/<method>/RESULTS.md`.

**Deployment checks (shortlist, α = 1 %).**

| Detector | Blocked | Never refitted | Weekly refit, training tail | Weekly refit, out-of-sample, test weeks | … all scored weeks | Real faults (oos) |
|---|---|---|---|---|---|---|
| G | 0.37 | 23.6 | 1.56 | 0.60 (0.15–1.15) | 1.77 | 2/4 |
| M | 0.25 | 33.9 | 3.28 | 0.52 (0.15–1.10) | 1.90 | 2/4 |
| Rc | 0.61 | 36.0 | 2.75 | 0.58 (0.23–0.99) | 2.08 | 4/4 |
| S-exo | 1.10 | 30.5 | 3.56 | 1.00 (0.42–1.76) | 2.23 | 0/4 |
| V-exo | 0.59 | 7.3 | 1.24 | 0.69 (0.46–0.96) | 1.17 | 4/4 |
| E-0.2-exo | 1.18 | 40.6 | 6.18 | 1.73 (0.62–3.08) | 2.69 | 0/4 |

Blocked and weekly-refit columns: test weeks 9, 14, 19 (the weeks scored by every setting); never refitted: its own test period
(26 April – 29 May). Source: `reports/robustness/RESULTS.md` §(a)–(d).

## Appendix E — Statistics of the evaluation

**Cluster bootstrap of a rate.** Rows are grouped into clusters (compartment × 7-day block); a replicate draws as many clusters
as observed, with replacement, and recomputes the pooled rate; 2,000 replicates, seed 0, percentile interval. Day blocks give
similar intervals; i.i.d. binomial intervals are about ten times narrower than the week-block ones.

**Bonferroni.** For $m$ tests at level α each run at α/m, $P(\cup_i A_i) \le \sum_i P(A_i) = \alpha$ — used for the three
univariate bands, T² + SPE, and the combinations.

**Interior excess.** Event $e$ gets $d_e = 1$ if an alarm on the injected copy falls in its interior window, $n_e = 1$ if an alarm
on the clean copy falls in the same window; the type's excess is $\bar d - \bar n$ with a percentile bootstrap over events.

**Walk-forward (D28).** For block $b \ge 4$: fit on fit-mask rows in $[t_b - 4\,\text{weeks}, t_b)$, drop set-points whose most
frequent value covers ≥ 99 % of those rows, score $[t_b - 1\,\text{day}, t_b + 7\,\text{days})$ and keep the week; score =
statistic tail score / its threshold.

**Out-of-sample threshold (D31).** $\tau_b$ = 99th percentile of the raw statistic ($D^2$ or chart $T^2$) on clean rows of blocks
$b-4, \dots, b-1$, each scored by its own past-only model; at least two weeks required, so the first recalibrated week is block 6
(27 January). Score $= \text{statistic}_t / \tau_b$, alarm when $> 1$.

![Figure A2](reports/figures/figA2_oos_threshold_inflation.png)

*Figure A2 — Weekly out-of-sample thresholds of the recommended detector; one abnormal week inflates the threshold for the next
four (Reference, IUACAAS).*

![Figure A3](reports/figures/figA3_window_sensitivity.png)

*Figure A3 — Weekly refit with a training-tail threshold: longer history lowers the context models' false-alarm rate but none
reaches 1 %.*

**Selection stability (rule R).** Eligible = pooled test interval reaching 1 % and ≥ 6/7 real faults; top group per category as
in §3.3; select the eligible detector in the most top groups (ties: fewer notifications). Re-applied to 2,000 paired resamples of
test clusters, events and real faults: λ = 0.2 selected in 98.2 % (98.0 % with exogenous set-points).

**Set-point feedback test.** For each compartment and set-point: leave-one-week-out partial R² of lagged X (lags 1–6) beyond
schedule, weather and the set-point's own lags; feedback if > 0.01 with an interval above 0.

## Appendix F — Decision log digest

| IDs | Topic |
|---|---|
| D1–D2 | Dataset chosen; a jittered toy dataset rejected (effective n = 18 for p = 12) |
| D3–D5 | Workflow: docs and shared code on `main`, one branch per method from `protocol-v1`, merged back |
| D6–D9 | X / context split, flag-don't-delete, UTC index, fault taxonomy |
| D10–D12 | Blocked split, logit RH, one-day buffer, 5-minute step, block-bootstrap intervals |
| D13–D18 | Regimes (sun × lamps), humidity-deficit fault rule, wind-down kept, risk window, per-compartment models, start-up excluded |
| D19 | Injection and detection parameters (protocol frozen) |
| D20–D22 | CO₂ trial kept, diurnal harmonics, interior check |
| D23 | Recommended detector (MEWMA λ = 0.2 on the context residual) |
| D24–D27 | Secondary VPD window, exogenous set-points only, scope of the claim, confirmatory test deferred |
| D28–D32 | Walk-forward design and outcome, report format, out-of-sample thresholds, deployment headline |

Full log with rationale and rejected alternatives: `PROGRESS.md`.

## Appendix G — Glossary

| Term | Meaning |
|---|---|
| α | Nominal false-alarm rate of a threshold (1 % here) |
| BIC | Bayesian information criterion, $-2\ln\hat L + m\ln n$ |
| Blocked split | Train/validation/test assigned by repeating 7-day blocks |
| χ²ₚ | Chi-squared distribution with p degrees of freedom |
| Context residual | Monitored variables minus their linear prediction from exogenous context |
| D² | Squared Mahalanobis distance |
| Excess | Detection rate minus the same rate in the same windows on clean data |
| GMM | Gaussian mixture model |
| Interior | The part of an injected event at least 15 min from both edges |
| MCD | Minimum covariance determinant (robust covariance) |
| MEWMA / MCUSUM | Multivariate exponentially weighted moving average / cumulative sum control chart |
| MSPC | Multivariate statistical process control |
| PAR | Photosynthetically active radiation (400–700 nm) |
| PCA | Principal component analysis |
| PR-AUC | Area under the precision–recall curve |
| RBC | Reconstruction-based contribution |
| RH | Relative humidity |
| SPE | Squared prediction error — distance from the principal-component subspace |
| T² | Hotelling's statistic — distance inside the principal-component subspace (or of the MEWMA chart vector) |
| Top group | Detectors whose 95 % interval overlaps the best detector's interval |
| VARX | Vector autoregression with exogenous inputs |
| VPD | Vapour-pressure deficit |
| Walk-forward | Refit at regular intervals on past data only, score the next period |
<!-- full:end -->
