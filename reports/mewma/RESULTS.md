# Results — method 07: multivariate control charts (MEWMA, MCUSUM)

> Branch `method/07-mewma` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/mewma.py` · notebook: `notebooks/07_mewma/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol, incl. the D22 interior check) · seeds: injection
> `copy_seed` base 0, bootstrap 0

## Method

Charts on context residuals e_t from method 06. **MEWMA** (Lowry et al. 1992): Z_t = λ e_t + (1 − λ) Z_{t−1},
T²_t = Z_tᵀ Σ_Z⁻¹ Z_t with Σ_Z estimated on the training rows. **MCUSUM** (Crosier 1988) on whitened residuals
w_t = Σ_e^{-1/2} e_t: S_t = 0 if ‖S_{t−1} + w_t‖ ≤ k, else (S_{t−1} + w_t)(1 − k / ‖S_{t−1} + w_t‖); statistic ‖S_t‖². Score:
−log10 tail probability of the chart statistic, threshold −log10 α; `explain` = RBC of the chart vector. A missing residual keeps
the chart state.

| Variant | Chart | Residual | Tail |
|---------|-------|----------|------|
| **E — primary** (declared before evaluation) | MEWMA λ = 0.05 (≈ 3 h memory) | static S (method 06) | training |
| E-0.2 | MEWMA λ = 0.2 (≈ 45 min) | S | training |
| E-0.01 | MEWMA λ = 0.01 (≈ 16 h) | S | training |
| E-val | MEWMA λ = 0.05 | S | clean validation (§4.7 literal) |
| C | MCUSUM k = 0.5 | S | training |
| C-V | MCUSUM k = 0.5 | VARX innovation (method 06 V) | training |

S, not the VARX innovation, is the input of the primary because the innovation forgets a persistent offset after one step
(method 06). **C-V was added after a pre-evaluation sanity check** (Reference, AICU) showed that MCUSUM on S never resets; the
primary was not changed. References re-run on the same injections: S, V (method 06), M (method 02).

## Assumptions checked

- **Textbook covariance:** det(Σ_Z empirical) / det(λ/(2 − λ) Σ_e) = 3,190–8,718 (λ = 0.05), 207–350 (0.2), 27,000–99,600
  (0.01) — the chart is 2.4–6.8× wider per variable than the independence formula predicts, because the static residuals are close
  to a random walk (lag-1 ACF ≈ 0.9). Σ_Z is estimated; the analytic limit would alarm almost permanently.
- **Chart autocorrelation:** lag-12 ACF of T² 0.80–0.88 (E), 0.95–0.97 (E-0.01) — alarms arrive in long runs (below).
- **MCUSUM on S:** median statistic on test 2.7·10⁵–5.7·10⁷ (training q99 5·10⁵–2·10⁶): with week-level residual offsets above
  k = 0.5 the vector S_t grows without reset. On innovations (C-V): median 1.3–14, q99 270–1,590.

## Fitted parameters

Per compartment: S's regression (23 coefficients per variable) and residual covariance; Σ_Z (6 unique entries) or, for MCUSUM,
Σ_e^{±1/2}; λ or k; the sorted training chart statistic (tail).

## Calibration (clean data, α = 1 %)

| Compartment | E test | E val | E val w/o wind-down | E-0.2 test | E-0.01 test | E-val test | C-V test | S test |
|-------------|--------|-------|---------------------|------------|-------------|------------|----------|--------|
| Reference | 0.88 (0.00–1.76) | 3.08 | 2.77 | 0.73 | 0.00 | 0.00 | 2.47 | 0.62 |
| AICU | 2.20 (0.73–3.67) | 1.84 | 1.32 | 1.89 | 3.26 | 0.49 | 4.16 | 2.24 |
| Automatoes | 0.39 (0.00–1.15) | 6.64 | 3.48 | 0.46 | 0.00 | 0.00 | 0.00 | 0.46 |
| Digilog | 1.53 (0.00–3.05) | 5.64 | 0.35 | 1.63 | 0.77 | 0.00 | 1.49 | 1.55 |
| IUACAAS | 0.00 (0.00–0.00) | 4.09 | 0.07 | 0.15 | 1.28 | 0.00 | 0.00 | 0.68 |
| TheAutomators | 2.86 (0.74–5.32) | 4.87 | 5.18 | 1.57 | 6.86 | 1.24 | 4.37 | 1.84 |
| **mean** | **1.31** | **4.36** | **2.20** | **1.07** | **2.03** | **0.29** | **2.08** | **1.23** |

- E: mean 1.3× nominal on test, no interval above 1 %; **sensitive to level shifts** — validation 4.4 % with the wind-down block
  (2.2 % without), the opposite of V (method 06), which ignores them.
- **C (MCUSUM on S): 38–73 % on test** — unusable.
- α = 0.1 %: E 0.26 %, E-0.2 0.09 %, E-0.01 0.68 %, C-V 0.75 % (test means).

**Alarm stream (clean test, α = 1 %, medians):**

| | E | E-0.2 | E-0.01 | C-V | S | V |
|---|---|---|---|---|---|---|
| mean alarm run (rows) | 31 | 10.8 | 52 | 26.6 | 2.8 | 1.2 |
| notifications per day (mean) | 0.19 | 0.27 | 0.12 | 0.26 | 1.34 | 2.26 |
| ARL₀ — hours between alarm runs | 168 | 104 | 223 | 112 | 18 | 11 |

At similar row rates the charts merge alarms into rare, long episodes: about one notification per week for E.

## Detection

**Real faults (Reference, 7 events).** E-0.2, S: 7/7; C-V 6/7; E 4/7; E-val 3/7; E-0.01 2/7 — smoothing charts miss the short
(30–55 min) faults.

**Injected anomalies — interior excess (D22: alarms in [start + 15 min, end − 15 min] minus the null), pooled.**

| Type | Magnitude | E | E-0.2 | E-0.01 | C-V | S | V | M |
|------|-----------|---|-------|--------|-----|---|---|---|
| I2 correlation break | 0.5 / 1 / 1.5 / 2 σ | 0.03 / 0.19 / 0.33 / 0.53 | 0.09 / 0.31 / 0.50 / 0.75 | 0.02 / 0.06 / 0.11 / 0.15 | 0.06 / 0.14 / 0.26 / 0.39 | 0.13 / 0.29 / 0.50 / 0.76 | ≈ 0 | 0.03 / 0.15 / 0.23 / 0.44 |
| I3 stuck | 1 / 3 / 6 / 12 h | 0.01 / 0.10 / 0.33 / 0.53 | 0.02 / 0.13 / 0.33 / 0.46 | 0.00 / 0.04 / 0.22 / 0.45 | 0.00 / 0.05 / 0.28 / 0.47 | 0.02 / 0.07 / 0.24 / 0.26 | < 0 | ≈ 0 |
| I4 drift | 1 / 2 / 3 / 4 σ | 0.36 / 0.69 / 0.89 / 0.86 | 0.36 / 0.68 / 0.75 / 0.80 | 0.44 / 0.77 / 0.90 / 0.90 | 0.41 / 0.65 / 0.81 / 0.85 | 0.27 / 0.37 / 0.41 / 0.46 | ≈ 0 | 0.06 / 0.37 / 0.70 / 0.79 |
| I5 context | 1 / 3 h | 0.13 / 0.60 | 0.46 / 0.57 | 0.01 / 0.19 | 0.20 / 0.50 | 0.50 / 0.52 | ≈ 0 | < 0 |

**Paired (interior, 95 % bootstrap CI over events).** E − S: I3 **+0.09 (0.06–0.13)**, I4 **+0.32 (0.25–0.38)**, in-band I2
−0.12 (−0.17 – −0.07), I5 −0.20 (−0.29 – −0.11). E − V: I3 +0.30, I4 +0.65, in-band I2 +0.20, I5 +0.32. E-0.01 − S: I4 +0.37
(0.30–0.44), I3 +0.03 (−0.01–0.07).

**Harness metrics.** I1 (spikes) are smoothed away: E excess 0.02–0.18 (S 0.63–0.94, V 0.89–0.94). Median delay of detected
I4: E 7.5–15 h, S 7–11 h, C-V 3–14 h — the charts detect more drifts, not earlier ones; I3: E 0–5.3 h.

**Point-wise PR-AUC (threshold-free).** E-0.2 has the best values of all methods so far for I2 (2σ 0.66; S 0.64), I3 (12 h 0.68;
S 0.66) and I5 (3 h 0.61; S 0.51), and is close to S on I4 (0.69–0.91 vs 0.66–0.92). E: I4 0.69–0.83, I3 12 h 0.63.

**Attribution (top-1, detected I1/I2/I4).** E-val 0.91, E-0.2 0.91, E 0.87, V 0.87, S 0.86, C-V 0.85, E-0.01 0.80, C 0.39.

## Failure cases

- **Spikes and short faults:** accumulation smooths them out (E: I1 excess ≤ 0.18; real faults 4/7). Smaller λ makes it worse.
- **Level shifts in normal operation** (wind-down, strategy changes) are accumulated like faults: E validation 4.4 %.
- **MCUSUM on autocorrelated residuals** never resets — the reference value k must exceed the normal local offsets, or the input
  must be (nearly) independent (C-V).
- **Textbook Σ_Z** is off by orders of magnitude on autocorrelated residuals.

## For the final comparison (branch 08 and `main`)

- **Persistent faults (I3, I4):** E / E-0.01 on S are the best detectors; **spikes, short faults (I1, real faults):** S or V;
  **I2, I5:** S or E-0.2.
- **E-0.2** is the best single compromise found: calibrated, 7/7 real faults, best PR-AUC on I2/I3/I5, ≈ 0.3 notifications/day.
- A combined detector (Bonferroni max of S and a chart on S, or of V and E) is a natural candidate for the final benchmark.
