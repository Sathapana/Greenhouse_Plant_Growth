# Results — method 06: residual-based detectors (VARX, Kalman)

> Branch `method/06-residual-based` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/residual_based.py` · notebook: `notebooks/06_residual-based/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol) · seeds: injection `copy_seed` base 0, bootstrap 0

## Method

Exogenous context c_t = method 05's Rc design (regime dummies, UTC-hour harmonics `features.diurnal` (D21), Iglob, Tout,
AbsHumOut, Windsp) + the 11 climate set-points (`features.SETPOINT_COLS`). Actuators excluded (feedback, D13). Score: D² of the
residual / innovation with its training covariance, as −log10 of a tail probability, threshold −log10 α; `explain` = RBC.

| Variant | Residual | Tail |
|---------|----------|------|
| **V — primary** (declared before evaluation) | VARX(p): x_t − (a + Σᵢ Aᵢ x_{t−i} + B c_t), p ∈ {1, 2, 3, 6, 12} by BIC | empirical (training innovations) |
| V-χ² | as V | χ²₃ (the §4.6 claim) |
| K | steady-state Kalman local level on the static residual; per-variable σ²_ε, σ²_η by MLE (`statsmodels` `UnobservedComponents`) | empirical |
| S | static x_t − B c_t (no dynamics) | empirical |

References re-run on the same injections: Rc (method 05) and M (method 02). The empirical tail is primary because conditioned
residuals are heavy-tailed (EXP-2026-10-25-011/012).

## Assumptions checked

| | V | K | S | Rc |
|---|---|---|---|---|
| lag-1 ACF of the Tair residual (test, median) | 0.11 | 0.10 | 0.91 | 0.96 |
| lag-12 (1 h) ACF of D² | 0.13 | 0.11 | 0.37 | 0.45 |
| residual sd / X sd (Tair / CO₂) | 0.08 / 0.24 | 0.10 / 0.29 | 0.25 / 0.54 | 0.38 / 0.68 |
| Mardia b₂, training (Gaussian 15) | 58 | 65 | 25 | 19 |
| training rate at χ²₃(0.99) | 5.3 % | 5.5 % | 3.0 % | 2.4 % |

- **VARX order:** BIC selects p = 6 (30 min) in all six compartments.
- **Kalman:** steady-state gains 0.64–1.00 — the static residual behaves almost like a random walk at 5 min, and the filter is
  close to first differencing.
- **Whitening works in time** (ACF ≈ 0.1), but the innovations are far from Gaussian (b₂ ≈ 60): spikes in an otherwise smooth
  series.

## Fitted parameters

V: intercept, 6 × 3 × 3 autoregressive coefficients and 22 exogenous coefficients per variable; innovation covariance (6);
sorted training D². K: S's coefficients, three gains; innovation covariance. S: 23 coefficients per variable; residual covariance.

## Calibration (clean data, α = 1 %)

| Compartment | V test | V val | V val w/o wind-down | V-χ² test | K test | S test | Rc test |
|-------------|--------|-------|---------------------|-----------|--------|--------|---------|
| Reference | 0.73 (0.17–1.29) | 0.90 | 0.82 | 3.29 | 0.94 | 0.62 | 1.54 |
| AICU | 1.10 (0.15–2.45) | 1.22 | 1.23 | 4.99 | 1.54 | 2.24 | 1.27 |
| Automatoes | 0.52 (0.17–0.80) | 0.40 | 0.38 | 3.08 | 0.55 | 0.46 | 0.20 |
| Digilog | 0.84 (0.62–1.13) | 1.41 | 0.97 | 5.79 | 0.75 | 1.55 | 0.86 |
| IUACAAS | 1.38 (0.25–3.45) | 1.58 | 0.91 | 5.16 | 1.73 | 0.68 | 0.75 |
| TheAutomators | 0.93 (0.40–1.43) | 0.62 | 0.60 | 5.24 | 1.22 | 1.84 | 0.41 |
| **mean** | **0.92** | **1.02** | **0.82** | **4.59** | **1.12** | **1.23** | **0.84** |

- **V is calibrated** (every week-block interval contains 1 %) and is the first model **unaffected by the wind-down block**
  (validation 1.02 % with it, 0.82 % without; M: 3.41 / 1.33 %) — innovations ignore slow level changes.
- **V-χ² is not** (4.6 %): whitened innovations are not χ²₃; the inflation is heavy tails, not autocorrelation.
- α = 0.1 %: V 0.12 %, K 0.14 %, S 0.09 %, V-χ² 2.5 % (test means).

**§4.6 question — does whitening fix the false-alarm inflation?** No: it removes the *clustering* (mean alarm run 1.19 rows for V
vs 1.86 for Rc, 2.80 for S), not the inflation (χ² 4.6 %). A side effect for the grower: independent alarms do not merge, so at
the same rate V sends **2.27 notifications per day** vs 0.93 for Rc.

## Detection

**Real faults (Reference, 7 events).** S, Rc, V-χ²: 7/7. V, K: 6/7 (miss the one-row HumDef mismatch, 2019-12-16 11:05).

**Injected anomalies, harness metrics (pooled; excess = recall − null).**

| Type | Magnitude | Recall V (null) | Excess V / S / Rc | PR-AUC V / S / Rc | Median delay V / S |
|------|-----------|-----------------|-------------------|-------------------|--------------------|
| I1 spike | 2 / 3 / 4 / 6 σ | 0.99 / 1.00 / 1.00 / 1.00 (0.06–0.11) | 2σ: 0.93 / 0.63 / 0.52 | 2σ: 0.30 / 0.51 / 0.42 | 0 / 0 min |
| I2 correlation break | 0.5 / 1 / 1.5 / 2 σ | 0.74 / 0.84 / 0.97 / 0.95 (0.22–0.29) | 2σ: 0.66 / 0.73 / 0.57 | 2σ: 0.17 / 0.64 / 0.58 | 0 / 11–48 min |
| I3 stuck | 1 / 3 / 6 / 12 h | 0.21 / 0.43 / 0.58 / 0.75 (0.12–0.53) | 12 h: 0.23 / 0.24 / 0.23 | 12 h: 0.39 / 0.66 / 0.57 | 1–11 h / 0.8–5 h |
| I4 drift | 1 / 2 / 3 / 4 σ | 0.87 / 0.99 / 1.00 / 1.00 (0.66–0.71) | 4σ: 0.29 / 0.44 / 0.65 | 4σ: 0.64 / 0.92 / 0.90 | 8–16 h / 7–11 h |
| I5 context | 1 / 3 h | 0.97 / 0.98 (0.14 / 0.23) | 1 h: 0.83 / 0.42 / 0.24 | 1 h: 0.09 / 0.45 / 0.25 | 0 / 0 min |

**Boundary check — what does V actually detect?** For I2–I5, events have edges: I2/I5 segments are spliced in from another day
(the value jumps at start and end), I3/I4 end with a jump back to the true series. Per event (same seeds): alarm in the first
10 min (onset), alarm only in [end, end + 1 h] (end jump), and alarm in the **interior** [start + 15 min, end − 15 min] vs the same
interior windows on clean data.

| Type | Onset V | End jump only V | Interior excess V | K | S | Rc |
|------|---------|-----------------|-------------------|---|---|----|
| I2 | 0.70 | 0.11 | **+0.02** | −0.00 | **+0.42** | +0.26 |
| I3 | 0.02 | 0.31 | **−0.06** | −0.05 | **+0.15** | +0.10 |
| I4 | 0.02 | 0.22 | **+0.04** | 0.00 | +0.38 | **+0.47** |
| I5 | 0.83 | 0.10 | **−0.01** | −0.06 | **+0.51** | +0.17 |

V and K detect the **edges** of injected events, not the anomalous state: one-step innovations are change detectors. Their
harness recall for I2–I5 (and their I2/I5 attribution) is inflated by the injection design (D19); only I1, a genuine jump, is a
fair win (excess 2σ 0.93 vs Rc 0.52). The static S and Rc see the anomaly inside the window.

**Paired comparisons (harness level, 95 % bootstrap CI over events).** S vs Rc: in-band I2 +0.12 (0.08–0.18), I3 +0.04
(0.01–0.08), I5 +0.25 (0.17–0.34), I4 −0.11 (−0.17 – −0.05; S's null is higher, 0.52–0.60 vs 0.35–0.40). V vs Rc: in-band I2
+0.42, I5 +0.60 (both edge effects, see above), I4 −0.21 (−0.27 – −0.14).

**S — set-points help.** S has the best point-wise PR-AUC of all detectors so far on every type and magnitude except I1 3σ
(0.78 vs Rc 0.80) and 6σ (0.994 vs 1.000): I2 2σ 0.64, I3 12 h 0.66, I4 4σ 0.92, I5 0.45 / 0.51 (Rc 0.25 / 0.25). Its calibration
is slightly loose: 1.23 % on test (above 1 % in three compartments, no interval above 1 %), 2.49 % on validation with the
wind-down block.

**Attribution (top-1, detected I1/I2/I4).** Rc 0.90, V 0.87 (mostly onset alarms), S 0.86, M 0.86, V-χ² 0.83, K 0.82.

## Failure cases

- **One-step innovations forget persistent anomalies:** once a stuck value, drift or swapped segment has started, the lags (V) or
  the adaptive level (K) follow it; only the change is flagged. K is the extreme case (gain ≈ 1).
- **χ² for whitened innovations:** 4.6 % at nominal 1 % (heavy tails, b₂ ≈ 60).
- **More notifications:** whitened alarms do not cluster (2.3 per day for V at a calibrated rate).
- **Injection edges:** the D19 injections reward change detectors at the event boundaries (D22 interior check, see above).
- Numerical note: `scipy.stats.chi2.logsf` (and `f.logsf`) underflow to −inf for very large statistics (χ²₃ beyond ≈ 1400);
  innovations reach D² ≈ 10⁴ on injected spikes. Fixed in shared code (`greenhouse_ad.tails`, `main` commit `53270ae`), which
  this branch uses; methods 04/05 were checked unaffected (no −inf ever occurred, scores identical to ≤ 4·10⁻¹⁶).

## For the next methods / the protocol

- **07 MEWMA** should accumulate the *static* residuals (S): it turns a persistent offset into growing evidence instead of
  discarding it like a one-step innovation.
- **Combination:** S (state) + V (change) are complementary; a Bonferroni max of the two is a candidate for the final comparison.
- **Protocol consequence (D22):** D19's spliced/stepped injections credit dynamic detectors for event edges. The interior check
  is now a supplementary harness metric (`interior recall` / `interior null`; `protocol-v1` unchanged) for branches 06–08 and the
  final comparison.
