# Results — method 01: univariate bands

> Branch `method/01-univariate-baseline` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/univariate.py` · notebook: `notebooks/01_univariate-baseline/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol) · seeds: injection `copy_seed` base 0, bootstrap 0

## Method

Per-variable bands on X = {Tair, logit RH, CO2air}; an alarm if any variable leaves its band. Bonferroni: each variable at
α/3. Score = max over variables of −log10 p_j (two-sided tail probability); threshold(α) = −log10(α/3); `explain` returns the
per-variable −log10 p_j.

| Variant | Bands | Regimes (D13) |
|---------|-------|---------------|
| **G — primary** (declared before evaluation) | Gaussian, mean ± z·σ | global |
| Q | empirical quantiles of the training data | global |
| G\|r | Gaussian | per sun × lamps regime (fallback to global if < 500 rows) |
| Q\|r | empirical quantiles | per regime |

## Assumptions checked

- **Marginal shape.** Training skewness −0.84 … 1.41 (largest: Digilog Tair), excess kurtosis −1.23 … 2.05 — moderate departures
  from Gaussian; the quantile variants make no shape assumption.
- **Dependence.** Bonferroni needs none; with |ρ| up to 0.68 between variables it is conservative.
- **Independence over time** is not assumed by the bands, but alarms come in runs — rates carry block-bootstrap intervals (D12).

## Fitted parameters

Per compartment (D17), on training rows of the D18 fit mask (≈ 23,000 rows): G stores μ_j, σ_j; Q stores the sorted training
values (quantile resolution: smallest tail probability 2/(n + 1) ≈ 9·10⁻⁵, finer than α/3 at α = 0.1 %); regime variants the same
per regime (all four regimes ≥ 500 rows in every compartment).

## Calibration (clean data, α = 1 %)

Rate % per compartment (week-block 95 % CI). Mean over compartments in the last row.

| Compartment | G test | G val w/o wind-down | Q test | G\|r test | Q\|r test |
|-------------|--------|---------------------|--------|-----------|-----------|
| Reference | 0.45 (0.00–1.34) | 0.80 (0.00–1.97) | 0.47 (0.00–1.41) | 2.57 (0.80–4.34) | 1.38 (0.15–3.29) |
| AICU | 0.66 (0.00–1.95) | 0.92 (0.07–1.77) | 0.26 (0.01–0.72) | 2.20 (0.71–3.45) | 1.92 (0.64–3.11) |
| Automatoes | 0.55 (0.00–1.34) | 2.31 (0.00–4.65) | 0.17 (0.02–0.32) | 0.41 (0.07–0.74) | 0.52 (0.22–0.77) |
| Digilog | 0.88 (0.09–2.28) | 2.02 (0.30–5.13) | 1.11 (0.20–2.26) | 3.23 (0.62–6.37) | 7.52 (2.26–13.13) |
| IUACAAS | 0.58 (0.00–1.75) | 0.32 (0.00–0.97) | 2.70 (0.58–5.76) | 2.63 (0.91–5.32) | 2.76 (1.07–4.45) |
| TheAutomators | 0.58 (0.00–1.53) | 0.45 (0.00–1.30) | 1.17 (0.00–3.06) | 5.01 (1.93–8.09) | 3.73 (0.64–6.82) |
| **mean** | **0.62** | **1.14** | **0.98** | **2.68** | **2.97** |

- G: every test interval contains 1 %; ≈ 0.8 false alarms per day. Validation *with* the wind-down block: mean 3.2 %
  (Automatoes 6.5 %, Digilog 7.6 %) — the D15 effect, removed by the sensitivity check.
- At α = 0.1 %, G test 0.00–0.35 % (mean 0.17 %): conservative.
- Regime variants alarm ≈ 3× nominal — the same failure as regime-conditional bands in EDA 03 and Gaussian regime models in EDA 06.

## Detection

**Real faults (Reference, 7 events).** G and Q: 6/7; miss = 2019-12-16 11:05 (one-row HumDef mismatch, values unremarkable).
G|r, Q|r: 7/7 (at 3–4× the false-alarm rate).

**Injected anomalies — G (pooled over compartments; null = same windows on clean data).**

| Type | Magnitude | Recall | Null | PR-AUC | Attribution top-1 | Median delay |
|------|-----------|--------|------|--------|-------------------|--------------|
| I1 spike | 2 / 3 / 4 / 6 σ | 0.16 / 0.64 / 0.88 / 1.00 | 0.01–0.04 | 0.05 / 0.37 / 0.75 / 1.00 | 0.95–1.00 | 0 min |
| I2 correlation break | 0.5 / 1 / 1.5 / 2 σ | 0.09 / 0.20 / 0.16 / 0.33 | 0.08–0.11 | 0.11 / 0.15 / 0.28 / 0.37 | 0.28–0.96 | 23–135 min |
| I3 stuck | 1 / 3 / 6 / 12 h | 0.05 / 0.02 / 0.08 / 0.12 | 0.02–0.15 | 0.03–0.36 | — | — |
| I4 drift | 1 / 2 / 3 / 4 σ | 0.23 / 0.38 / 0.88 / 1.00 | 0.20–0.24 | 0.55–0.81 | 0.36–0.87 | 12–16 h |
| I5 context | 1 / 3 h | 0.10 / 0.18 | 0.11 / 0.19 | 0.04 / 0.07 | — | — |

**H1 premise.** I2 events whose injected values stay inside the training 99 % band: G recall 0.05–0.10 vs null 0.09–0.13
(Q 0.06–0.07 vs 0.08–0.11) — chance level. Events leaving the band: 0.33–0.62. Univariate bands see correlation breaks only
when they produce out-of-range values.

**Regime variants (threshold-free).** PR-AUC for I5 0.24–0.37 (G: 0.04–0.07); I1 at 2σ recall 0.63 (G: 0.16) — context and
narrower within-regime spreads help, but only at ≈ 3× the nominal false-alarm rate.

## Failure cases

- I2 inside the marginal range, I3 (stuck values look normal), I5 (no context) — at chance for the primary variant.
- Validation-based thresholds would be distorted by the wind-down block (D15); G uses analytical thresholds, so it is unaffected.
- A channel mismatch with plausible values (HumDef-only fault) is invisible to any band on X.
- Regime-conditional Gaussian/quantile bands are not calibrated.

## For the next methods

- **02 Mahalanobis** must show the *in-band* I2 detection that bands cannot (H1), at a calibrated α.
- **05 regime-conditional** must keep the I5 sensitivity of regime bands without their ≈ 3× false-alarm rate.
- **06/07 residual / MEWMA** target I3 and slow I4 (here: I3 at chance; I4 at 1σ near the 25-h window's null rate, and a
  median delay of 12–16 h even when detected).
