# Results — method 05: regime-conditional models

> Branch `method/05-regime-conditional` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/regime_conditional.py` · notebook: `notebooks/05_regime-conditional/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol) · seeds: injection `copy_seed` base 0, bootstrap 0,
> GMM `random_state` 0

## Method

All variants score −log10 of a tail probability; threshold(α) = −log10 α. `explain` = reconstruction-based contributions
(Alcalá & Qin 2009) of D² under the row's model.

| Variant | Model | Tail |
|---------|-------|------|
| **Ra — primary** (declared before evaluation) | §4.5 (a): μ_r, Σ_r per D13 regime (sun × lamps); rare/missing regime → global | empirical: training D² of the same regime, (#≥ d + 1)/(n_r + 1) |
| Ra-F | as Ra | Gaussian prediction F(p, n_r − p) — spec-literal |
| Rc | linear conditional mean of X on regime dummies + UTC-hour harmonics (`features.diurnal`, D21) + Iglob, Tout, AbsHumOut, Windsp; D² of the residual (residual covariance) | empirical |
| GMM | §4.5 (b): Gaussian mixture on standardised X, 1–24 components by BIC; −log p(x) | empirical |

The empirical tail is primary because of EXP-2026-10-25-011 (run before this branch): conditioned residuals are heavy-tailed
(χ² limits 2.4–3.7 % at nominal 1 %; training quantiles 0.7–1.1 % on test), and validation quantiles are distorted by the
wind-down block (D15). Rc uses exactly the context that EXP-2026-10-25-011 found to remove the day/season structure; actuators are
excluded (feedback, D13) and set-points are left to branch 06. References re-run on the same injections: M (method 02), G|r
(method 01 regime bands).

## Assumptions checked

- **Within-regime Gaussians:** cond(R) 1.5–9.3; Mardia b₂ 13.3–28.6 (Gaussian 15); training rate at the F limit 0.4–5.0 % (nominal
  1 %) → heavy tails in most regimes. Correlations change sign between regimes (ρ(T, CO₂) −0.62 … +0.57), as in EDA 05/06.
- **Narrowing vs global Σ̂ (training):** Ra 0.07–0.19 (geometric mean of det Σ_r / det Σ̂), Rc 0.02–0.15.
- **GMM:** BIC keeps falling to 19–24 components (cap 24 binding in AICU, Digilog, IUACAAS) — a flexible density estimate, not a
  handful of interpretable regimes.
- All regimes have ≥ 4,157 training rows (no fallback needed except missing-regime outage rows).

## Fitted parameters

Ra: per regime μ_r (3), Σ_r (6) and the sorted training D² (tail); Rc: 12 regression coefficients per variable (intercept, 3
regime dummies, 4 harmonics, 4 weather), residual covariance (6), sorted training D²; GMM: k components × (weight, mean, full
covariance) plus the sorted training −log p.

## Calibration (clean data, α = 1 %)

Rate % per compartment (week-block 95 % CI). Mean over compartments in the last row.

| Compartment | Ra test | Ra-F test | Rc test | Rc val w/o wind-down | GMM test | M test | G\|r test |
|-------------|---------|-----------|---------|----------------------|----------|--------|-----------|
| Reference | 0.73 (0.16–1.71) | 1.83 (0.55–3.10) | 1.54 (0.22–3.32) | 0.92 (0.45–1.41) | 1.33 (0.12–3.53) | 0.30 (0.00–0.89) | 2.57 (0.80–4.34) |
| AICU | 2.34 (0.25–5.21) | 2.99 (0.50–5.96) | 1.27 (0.05–3.29) | 2.40 (0.40–4.41) | 1.49 (0.97–2.02) | 0.39 (0.00–1.16) | 2.20 (0.71–3.45) |
| Automatoes | 0.86 (0.10–1.70) | 0.83 (0.10–1.74) | 0.20 (0.01–0.53) | 0.97 (0.02–1.91) | 1.19 (0.07–2.50) | 0.57 (0.10–1.04) | 0.41 (0.07–0.74) |
| Digilog | 3.52 (1.00–5.83) | 3.38 (1.02–5.75) | 0.86 (0.07–2.33) | 0.81 (0.29–1.66) | 2.30 (0.74–3.96) | 1.07 (0.05–2.81) | 3.23 (0.62–6.37) |
| IUACAAS | 1.37 (0.52–2.22) | 3.53 (1.48–6.86) | 0.75 (0.00–1.49) | 0.33 (0.17–0.61) | 4.61 (1.46–7.77) | 0.46 (0.02–1.20) | 2.63 (0.91–5.32) |
| TheAutomators | 2.63 (0.92–4.36) | 5.06 (2.08–8.04) | 0.41 (0.07–0.78) | 0.19 (0.02–0.46) | 4.02 (0.45–7.62) | 0.29 (0.00–0.86) | 5.01 (1.93–8.09) |
| **mean** | **1.91** | **2.94** | **0.84** | **0.94** | **2.49** | **0.51** | **2.68** |

- **Rc is calibrated** (no interval above 1 %; ≈ 1.0 false alarm/day). At α = 0.1 %: test mean 0.05 %.
- **Ra is not**: 1.9× nominal on average, above 1 % in four of six compartments (the wide week-block intervals still contain 1 %
  everywhere). Test false alarms concentrate in single regimes (AICU night+lamps 6.2 %, Digilog day+lamps 9.0 %): within-regime
  levels shift between weeks, and Ra conditions on nothing but the regime label. The empirical tail fixes the heavy-tail part
  (Ra-F 2.9 %, three intervals above 1 %), not the shift.
- GMM 2.5 % and G|r 2.7 % are also miscalibrated.
- **H2:** regime-only conditioning does **not** restore calibration (refuted in its PROJECT.md form); conditioning on regime +
  diurnal + weather with an empirical tail does.

## Detection

**Real faults (Reference, 7 events).** Ra, Ra-F, Rc, G|r: **7/7**, including the one-row HumDef mismatch of 2019-12-16 11:05
(missed by methods 01–04); Rc is the first to catch it at a calibrated false-alarm rate. GMM, M: 6/7.

**Injected anomalies (pooled; recall at α = 1 % with null; excess = recall − null).**

| Type | Magnitude | Recall Rc (null) | Excess Ra / Rc / M | PR-AUC Ra / Rc / GMM / M |
|------|-----------|------------------|--------------------|--------------------------|
| I1 spike | 2 / 3 / 4 / 6 σ | 0.54 / 0.93 / 0.99 / 1.00 (0.03–0.05) | 3σ: 0.83 / 0.90 / 0.78 | 3σ: 0.54 / 0.80 / 0.76 / 0.69 |
| I2 correlation break | 0.5 / 1 / 1.5 / 2 σ | 0.17 / 0.31 / 0.45 / 0.75 (0.12–0.18) | 2σ: 0.33 / 0.57 / 0.48 | 2σ: 0.38 / 0.58 / 0.53 / 0.53 |
| I3 stuck | 1 / 3 / 6 / 12 h | 0.07 / 0.12 / 0.30 / 0.45 (0.06–0.22) | 12 h: 0.16 / 0.23 / 0.07 | 12 h: 0.51 / 0.57 / 0.51 / 0.44 |
| I4 drift | 1 / 2 / 3 / 4 σ | 0.55 / 0.88 / 0.99 / 1.00 (0.35–0.40) | 3σ: 0.35 / 0.59 / 0.69 | 3σ: 0.84 / 0.87 / 0.84 / 0.81 |
| I5 context | 1 / 3 h | 0.34 / 0.31 (0.10 / 0.16) | 1 h: 0.40 / 0.24 / −0.03 | 1 h: 0.25 / 0.25 / 0.04 / 0.05 |

Rc has the best PR-AUC, or within 0.02 of the best (GMM at I2 0.5σ and I4 1–2σ), for I1–I4. I4's high raw recall comes with a
high null (25-h windows; 0.35–0.77 across conditional variants) — compare excess and PR-AUC.

**I5 — the regime-context swap (162 events, paired, 95 % bootstrap CI over events).**

| Variant | Recall | Excess over null | Excess − excess M |
|---------|--------|------------------|-------------------|
| Ra | 0.51 (0.43–0.59) | 0.40 (0.32–0.49) | +0.44 (0.35–0.53) |
| Ra-F | 0.62 (0.54–0.70) | 0.46 (0.38–0.55) | — |
| Rc | 0.33 (0.25–0.40) | 0.20 (0.13–0.28) | +0.24 (0.17–0.32) |
| GMM | 0.28 (0.22–0.35) | 0.06 (−0.01–0.13) | +0.10 (0.04–0.17) |
| G\|r | 0.49 (0.41–0.57) | 0.33 (0.25–0.41) | +0.36 (0.28–0.45) |
| M | 0.09 (0.04–0.13) | −0.04 (−0.07 – −0.01) | — |

**H1 — in-band I2 (355 events).** Excess over null: Rc 0.18 (0.14–0.23), GMM 0.20 (0.15–0.25), Ra 0.09, M 0.09, G|r 0.07. Paired vs
M: **Rc +0.09 (0.04–0.14)**, GMM +0.11 (0.05–0.17; miscalibrated), Ra +0.00 (−0.04–0.05).

**Attribution** (top-1 at the first alarm, detected I1/I2/I4): Rc **0.90** (884 events), M 0.86 (734), G|r 0.81, Ra 0.79 (891),
Ra-F 0.78, GMM 0.63 (988).

## Failure cases

- **Regime-only models drift:** per-regime μ_r, Σ_r are narrow but do not follow week-to-week level changes within a regime →
  1.9× (empirical tail) to 2.9× (F) nominal false alarms. Only explicit continuous context (diurnal + weather) fixes it.
- **GMM:** BIC drives it to 19–24 components; it over-alarms out of sample (2.5 %) and, being context-free, cannot see I5.
- **I5 sensitivity vs calibration trade-off:** the calibrated Rc catches half as much of I5 as the miscalibrated Ra.
- **I3 (stuck values)** improves only modestly (Rc 12 h excess 0.23) — a dynamic model is needed.

## For the next methods

- **06 residual-based** should start from Rc: add the set-points (EXP-2026-10-25-011: CO₂ R² 0.47 → 0.69) and the dynamics
  (VARX / Kalman), keep the empirical training-residual tail, and aim at I3 and slow I4 — the types static conditioning still
  misses.
- **07 MEWMA** on Rc residuals rather than raw X (the raw-X chart would inherit the day/season width).
- **Final comparison:** Rc is the calibrated reference for H1 (in-band I2) and I5; Ra documents what regime labels alone can and
  cannot do.
