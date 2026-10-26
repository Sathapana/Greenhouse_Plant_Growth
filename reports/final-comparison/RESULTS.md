# Final comparison — all methods under one protocol

> `main` (D5) · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25 · after merging branches 01–08
> Notebook: `notebooks/09_final-comparison/01_comparison.ipynb` · combination: `src/greenhouse_ad/detectors/combined.py`
> Evaluation: `greenhouse_ad.evaluate` per compartment, incl. the D22 interior check · seeds: injection `copy_seed` base 0,
> bootstrap 0, model `random_state` 0 · results cached in `data/processed/final_comparison.pkl` (regenerated, git-ignored)

## Design (declared before running)

15 detectors: the primary of every branch (G, M, R75, P\*, Ra, V, E, IF-C), the best secondary variants named in the branch
reports (Rc, S, E-0.2, AE-C) and three combinations — K-SE = S ⊕ E-0.2, K-VE = V ⊕ E, K-SVE = S ⊕ V ⊕ E, where ⊕ is the
Bonferroni max of −log10 p scores at α / k. Pooled metrics: test false-alarm rate over all compartments with a
(compartment × week-block) cluster bootstrap; per type the harness excess (I1) or interior excess (I2–I5, D22), events pooled over
compartments and magnitudes with an event bootstrap; PR-AUC, delay, attribution, real faults, notifications per day. H4: alarm rate
inside vs outside D16 risk windows. No single-number ranking; a recommendation is proposed as D23.

All per-type numbers reproduce the branch reports.

## Profile (α = 1 %)

| Detector | Test rate % (95 % CI) | Notif./day | Real faults | I1 | in-band I2 | I3 | I4 | I5 | Mean PR-AUC | Attribution |
|----------|----------------------|------------|-------------|----|------------|----|----|----|-------------|-------------|
| G (01) | 0.62 (0.26–1.03) | 0.76 | 6/7 | 0.64 | −0.04 | −0.01 | 0.40 | −0.07 | 0.34 | 0.90 |
| M (02) | 0.51 (0.22–0.90) | 0.60 | 6/7 | 0.72 | 0.08 | 0.02 | 0.47 | −0.06 | 0.39 | 0.86 |
| R75 (03) | **2.51 (1.36–3.81)** | 2.20 | 6/7 | 0.74 | 0.11 | −0.02 | 0.38 | −0.08 | 0.39 | 0.81 |
| P\* (04) | 0.51 (0.15–0.96) | 0.69 | 6/7 | 0.55 | 0.01 | −0.01 | 0.33 | −0.09 | 0.32 | 0.75 |
| Ra (05) | **1.91 (1.16–2.76)** | 1.69 | 7/7 | 0.77 | 0.08 | 0.07 | 0.32 | 0.38 | 0.43 | 0.79 |
| Rc (05) | 0.84 (0.38–1.40) | 0.99 | 7/7 | 0.83 | 0.17 | 0.10 | 0.47 | 0.17 | 0.49 | 0.90 |
| S (06) | 1.23 (0.74–1.76) | 1.34 | 7/7 | 0.85 | 0.33 | 0.15 | 0.38 | **0.51** | **0.57** | 0.86 |
| V (06) | 0.92 (0.57–1.33) | 2.25 | 6/7 | 0.92 | 0.01 | −0.06 | 0.04 | −0.01 | 0.27 | 0.87 |
| E (07) | 1.31 (0.67–2.00) | **0.18** | 4/7 | 0.08 | 0.21 | **0.24** | **0.69** | 0.31 | 0.33 | 0.87 |
| **E-0.2 (07)** | 1.07 (0.48–1.76) | 0.27 | 7/7 | 0.42 | **0.34** | 0.24 | 0.64 | 0.50 | 0.45 | 0.91 |
| IF-C (08) | 0.77 (0.16–1.57) | 0.35 | 0/7 | 0.01 | 0.01 | 0.00 | 0.06 | 0.00 | 0.18 | 0.56 |
| AE-C (08) | 0.76 (0.21–1.49) | 0.81 | 7/7 | 0.71 | 0.11 | 0.09 | 0.46 | 0.15 | 0.49 | 0.89 |
| K-SE | 0.87 (0.41–1.44) | 0.72 | 7/7 | 0.83 | 0.26 | 0.16 | 0.45 | 0.43 | 0.56 | 0.89 |
| K-VE | 1.20 (0.65–1.82) | 1.28 | 7/7 | **0.93** | 0.14 | 0.14 | 0.42 | 0.20 | 0.37 | 0.91 |
| K-SVE | 1.10 (0.60–1.66) | 1.09 | 7/7 | 0.92 | 0.18 | 0.14 | 0.41 | 0.30 | 0.47 | 0.91 |

I1: harness excess (recall − null); I2–I5: interior excess (D22). Intervals per cell and the full PR-AUC / delay tables are in the
notebook (§3).

**Best per category, and the detectors not distinguishable from it (overlapping 95 % intervals):**

| Category | Best | Not distinguishable |
|----------|------|---------------------|
| I1 spikes | K-VE 0.93 | V, K-SVE |
| I2 correlation break | S 0.42 | E-0.2, K-SE |
| I2 inside the marginal range | E-0.2 0.34 | S, K-SE |
| I3 stuck | E 0.24 | E-0.2 |
| I4 drift | E 0.69 | E-0.2 |
| I5 context swap | S 0.51 | Ra, E-0.2, K-SE |

## Findings

1. **Calibration:** every detector's pooled test interval contains or lies below 1 % except Ra (1.91 %) and R75 (2.51 %).
2. **E-0.2 is in the top group for five of six categories** (all but spikes), calibrated, 7/7 real faults, 0.27 notifications/day,
   best attribution (0.91).
3. **S** has the best mean PR-AUC (0.57) and is top for I2 and I5, but sends 1.34 notifications/day and is weak on persistent faults.
4. **Combinations do not dominate:** splitting α between components costs the chart its sensitivity to persistent faults
   (K-SE I3/I4 0.16 / 0.45 vs E-0.2 0.24 / 0.64); K-VE / K-SVE are the best spike detectors.
5. **White-box beats black-box** (method 08): AE-C and IF-C are below the context-residual models on every category.
6. **H4 — no association** between alarms and disease-risk windows (below).

## H4 (exploratory) — alarms and D16 risk windows

Clean validation + test rows; 14.9 % of them lie in risk windows (RH > 90 % ≥ 4 h).

| Detector | Alarm rate inside % | Outside % | Ratio (95 % CI) | Ratio at D = 1 / 2 / 6 h |
|----------|---------------------|-----------|-----------------|--------------------------|
| G | 1.08 | 2.20 | 0.49 (0.10–1.65) | 0.52 / 0.57 / 0.67 |
| M | 1.39 | 2.20 | 0.63 (0.19–1.90) | 0.64 / 0.67 / 0.89 |
| R75 | 2.64 | 7.73 | 0.34 (0.13–0.66) | 0.32 / 0.33 / 0.50 |
| Ra | 2.39 | 2.08 | 1.15 (0.55–2.05) | 1.35 / 1.28 / 1.46 |
| Rc | 1.25 | 1.45 | 0.86 (0.24–2.12) | 1.00 / 0.97 / 1.28 |
| S | 1.85 | 1.93 | 0.96 (0.44–1.68) | 0.88 / 0.87 / 1.46 |
| V | 1.22 | 0.93 | 1.30 (0.39–2.73) | 1.24 / 1.26 / 1.61 |
| E-0.2 | 1.93 | 2.18 | 0.89 (0.32–1.80) | 0.70 / 0.74 / 1.49 |
| K-SE | 1.35 | 1.60 | 0.84 (0.30–1.62) | 0.77 / 0.76 / 1.34 |
| IF-C | 0.06 | 1.03 | 0.06 (0.00–0.17) | 0.06 / 0.06 / 0.10 |

(All 15 detectors in the notebook.) No interval lies above 1; at the D16 duration of 4 h no detector alarms more in risk windows.
Ratios rise towards 1.3–1.6 for the context models at D = 6 h (point estimates only). Humid nights are normal operation (EDA 07):
detectors that condition on context do not flag them, and the global models' point estimates are below 1 (significantly only
for R75 and IF-C). Without disease
labels this is association only — and there is none to report.

## Hypotheses H1–H4 (PROJECT.md) — verdicts

| Hypothesis | Verdict | Evidence |
|------------|---------|----------|
| **H1** — correlation breaks inside the marginal range are missed by univariate thresholds and detected by multivariate methods | **Supported** | In-band I2 interior excess: G −0.04 (−0.06 – −0.02), M 0.08 (0.04–0.13), Rc 0.17, S 0.33, E-0.2 0.34 |
| **H2** — a single global Mahalanobis model is miscalibrated (regimes, autocorrelation); regime conditioning and residual scoring restore calibration | **Mostly refuted; reframed** | M calibrated under the blocked split (0.51 %, 0.22–0.90); regime-only conditioning miscalibrated (Ra 1.91 %); context residuals with an empirical tail calibrated (Rc, S, V); χ² limits fail through heavy tails, not autocorrelation (VARX innovations 4.6 %, method 06); the real calibration risk is temporal — strategy changes such as the wind-down (D15) |
| **H3** — T² / SPE separate "extreme but consistent" from "broken" states; contributions identify the faulty variable | **Split refuted; attribution supported** | SPE does not single out I2 (method 04); RBC top-1 attribution 0.86–0.91 (M, Rc, S, E-0.2, combinations) |
| **H4** *(exploratory)* — alarms overlap with disease-risk windows | **Not supported** | Ratio ≤ 1.30, no interval above 1 at D = 4 h |

## Recommendation — D23 (approved 2026-10-25)

Recommend **E-0.2** — MEWMA (λ = 0.2) on the static context residual S (regime, UTC-hour harmonics, weather, set-points),
Σ_Z and threshold from the training rows — as the single detector for these data: top group in five of six anomaly categories,
calibrated, 7/7 real faults, about two notifications a week, explanations by RBC on the chart vector. **K-SE** (S ⊕ E-0.2) as the
alternative when isolated spikes matter more than stuck sensors and drifts.

Alternatives: S alone (best ranking, ≈ 5× the notifications, weak on persistent faults); no single recommendation (report only the
trade-off table).

**How E-0.2 was chosen (stated 2026-10-26, review issue 2).** The declared primary of method 07 was E (λ = 0.05). E-0.2 was
selected here, after seeing the test results of all 15 candidates — validation could not serve for selection because the
wind-down block distorts it (D15). Its test numbers are therefore optimistic (selected as the best of 15 on the same data);
how often the same rule would pick it again under resampling: EXP-2026-10-26-005.

**Note — D25 (2026-10-26, set-point leakage check, EXP-2026-10-26-003).** Two of the set-points are controller feedback in one
compartment each (Automatoes `window_pos_lee_vip`, Digilog `co2_vip`); the recommended detector is therefore **E-0.2-exo**, which
conditions only on the set-points exogenous in its compartment. It stays in the top group in the same five categories — 1.08 %
(0.48–1.79), 7/7 real faults, 0.27 notifications/day; the leakage gain of the all-set-point version was ≈ +0.02 on correlation
breaks and ≈ 0 elsewhere. The numbers above (with all set-points) stand as measured; `notebooks/00_protocol/04_setpoint_leakage.ipynb`.

**Scope — D26 (2026-10-26, robustness runs, EXP-2026-10-26-004, `reports/robustness/RESULTS.md`).** The blocked split measures
interpolation within one season and one compartment. Trained on Dec–Mar and tested on late Apr–May, E-0.2-exo alarms 40.6 % at
α = 1 % (every detector 7–41 %); fitted on another compartment, 37 % (median). The recommendation holds for a detector fitted per
compartment on data representative of the period it monitors — in deployment, refitted as season and strategy move. The one-step
VARX innovation (V-exo) is the drift- and transfer-robust change detector (7.3 %, 1.5 %) but is blind to stuck sensors and drifts.

**Deployment — D28–D32 (2026-10-26, `reports/robustness/RESULTS.md` §c–d).** Refitted every week on the last four weeks, E-0.2-exo
keeps its detection breadth but its training-tail threshold is optimistic one week ahead (7.5 % at α = 1 %, H7 refuted). With
thresholds from the previous four weeks' out-of-sample statistics it is near nominal on the test weeks (1.7 %, top group 5/6; H8
supported), with two caveats: 2.7 % over the season, and a threshold fragile after one bad week (0/4 real faults). The context
regression (Rc) is the robust alternative (0.6 % on the test weeks, 4/4 real faults). Headline: D32.

## Limits

- Six compartments of one season and one crop; anomalies are synthetic (D19) apart from 7 real Reference faults.
- Injection edges favour change detectors at the harness level; the interior metric (D22) corrects for it, not the recall itself.
- Validation-tail thresholds and charts are sensitive to strategy changes (wind-down, D15; Automatoes CO₂ trial, D20).
- H4 has no disease labels; the risk-window duration is a labelled proxy (D16).
