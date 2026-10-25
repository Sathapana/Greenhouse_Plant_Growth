# Results — method 04: PCA-MSPC (T² and SPE)

> Branch `method/04-pca-mspc` · protocol **`protocol-v1`** (METHODOLOGY.md v1.0, §2) · evaluated 2026-10-25
> Code: `src/greenhouse_ad/detectors/pca_mspc.py` · notebook: `notebooks/04_pca-mspc/01_evaluation.ipynb`
> Evaluation: `greenhouse_ad.evaluate.evaluate_all` (unchanged protocol) · seeds: injection `copy_seed` base 0, bootstrap 0

## Method

X standardised with the training mean and sd; PCA of the training correlation matrix (eigenvalues λ₁ ≥ λ₂ ≥ λ₃, loadings P).
With k retained components:

- **T²** = Σᵢ₌₁ᵏ tᵢ²/λᵢ — limit k(n+1)(n−1)/(n(n−k)) · F(k, n−k) (prediction distribution of a new row);
- **SPE** = ‖z − PₖPₖᵀz‖² — limit g·χ²_h, g = θ₂/θ₁, h = θ₁²/θ₂, θᵢ = Σⱼ₌ₖ₊₁ᵖ λⱼⁱ (Box 1954; Nomikos & MacGregor 1995);
  Jackson–Mudholkar (1979) computed for comparison.

Protocol score = max(−log10 p_T², −log10 p_SPE), threshold(α) = −log10(α/2): Bonferroni over the two statistics. `explain` =
reconstruction-based contributions (Alcalá & Qin 2009) of the statistic with the larger −log10 p; `explain_parts` gives both.

| Variant | k | Rule |
|---------|---|------|
| **P\* — primary** (declared before evaluation) | per compartment, k ∈ {1, 2} minimising element-wise PRESS on clean validation rows (Bro et al. 2008) | §4.4 "decided on validation data"; plain reconstruction error always falls with k |
| P2 | 2 | SPE = last component |

k = 3 gives SPE ≡ 0 and T² = D² (method 02). References re-run on the same seeded injections: M (method 02), G (method 01).

## Assumptions checked

| Compartment | λ₁ / λ₂ / λ₃ (% of variance) | PRESS k = 0 / 1 / 2 | k chosen |
|-------------|------------------------------|---------------------|----------|
| Reference | 48.3 / 36.7 / 15.0 | 1.06 / 1.11 / 1.50 | 1 |
| AICU | 53.8 / 34.9 / 11.3 | 1.04 / 0.82 / 1.60 | 1 |
| Automatoes | 53.5 / 33.8 / 12.7 | 1.17 / 1.26 / 2.20 | 1 |
| Digilog | 54.7 / 24.1 / 21.2 | 1.17 / 1.23 / 6.45 | 1 |
| IUACAAS | 54.5 / 35.2 / 10.4 | 1.07 / 0.90 / 1.79 | 1 |
| TheAutomators | 56.8 / 36.0 / 7.2 | 1.08 / 0.81 / 0.90 | 1 |

- **No low-dimensional structure** (as in EDA 06): PC1 = Tair against logit RH, PC2 mostly CO₂, PC3 7–21 %. PRESS picks k = 1
  everywhere (also without the wind-down block), yet in Reference, Automatoes and Digilog k = 1 predicts worse than the training
  mean (k = 0). PRESS measures prediction, not detection.
- **Limits:** F limit for T² = χ²_k to three decimals. SPE: Box = Jackson–Mudholkar within 0.3–4.3 % for k = 2 (h = 1, exact
  λ₃·χ²₁ at the Gaussian); 1–21 % apart for k = 1 (h = 1.4–2.0).
- **Per-statistic calibration on clean test (α/2 = 0.5 % each):** P\* T² 0.00 % in every compartment — PC1 has no tail beyond
  χ²₁, so half the α budget is never spent; P\* SPE 0.00–0.98 %. P2: T² 0.00–0.46 %, SPE 0.02–0.62 %.

## Fitted parameters

Per compartment: mean and sd (3 + 3), eigenvalues (3), loadings (3 × 3), k; limits derive from these (notebook §1–2).

## Calibration (clean data, α = 1 %)

Rate % per compartment (week-block 95 % CI). Mean over compartments in the last row.

| Compartment | P\* test | P\* val w/o wind-down | P\* val | P2 test | M test (method 02) |
|-------------|----------|-----------------------|---------|---------|--------------------|
| Reference | 0.00 (0.00–0.00) | 0.04 (0.00–0.11) | 1.62 (0.00–5.48) | 0.04 (0.00–0.11) | 0.30 (0.00–0.89) |
| AICU | 0.81 (0.00–2.29) | 1.11 (0.07–2.14) | 1.06 (0.21–1.92) | 0.46 (0.00–1.31) | 0.39 (0.00–1.16) |
| Automatoes | 0.16 (0.00–0.33) | 1.22 (0.05–2.38) | 5.65 (0.47–16.45) | 0.81 (0.05–1.56) | 0.57 (0.10–1.04) |
| Digilog | 0.98 (0.02–2.77) | 1.09 (0.42–1.80) | 3.56 (0.60–9.64) | 0.65 (0.00–1.75) | 1.07 (0.05–2.81) |
| IUACAAS | 0.50 (0.00–1.49) | 0.24 (0.00–0.71) | 0.64 (0.00–1.74) | 0.58 (0.02–1.24) | 0.46 (0.02–1.20) |
| TheAutomators | 0.63 (0.00–1.68) | 0.61 (0.00–1.79) | 0.74 (0.01–1.74) | 0.36 (0.00–0.93) | 0.29 (0.00–0.86) |
| **mean** | **0.51** | **0.72** | **2.21** | **0.48** | **0.51** |

- Both variants at or below nominal on test; ≈ 0.7 (P\*) and 0.6 (P2) false alarms per day. α = 0.1 %: test mean 0.18 % (P\*),
  0.09 % (P2).
- P\* is the least affected by the wind-down block so far (validation 2.2 % vs M 3.4 %, G 3.2 %).
- All P\* false alarms on test are SPE-dominated; P2: 5–100 % per compartment.

## Detection

**Real faults (Reference, 7 events).** 6/7 for every variant (same miss: 2019-12-16 11:05). At P\*'s first alarm SPE dominates in
4 events, T² in 2 (2020-01-08 Tair ramp; 2020-01-31 CO₂ −499 error).

**Injected anomalies (pooled over compartments; recall at α = 1 %; excess = recall − null).**

| Type | Magnitude | Recall P\* | Recall P2 | Recall M | Excess P\* / P2 / M | PR-AUC P\* / P2 / M |
|------|-----------|-----------|-----------|----------|---------------------|---------------------|
| I1 spike | 2 / 3 / 4 / 6 σ | 0.08 / 0.44 / 0.77 / 1.00 | 0.22 / 0.75 / 0.88 / 1.00 | 0.23 / 0.80 / 0.93 / 1.00 | 3σ: 0.41 / 0.73 / 0.78 | 3σ: 0.32 / 0.63 / 0.69 |
| I2 correlation break | 0.5 / 1 / 1.5 / 2 σ | 0.09 / 0.19 / 0.18 / 0.35 | 0.11 / 0.23 / 0.29 / 0.58 | 0.10 / 0.28 / 0.33 / 0.60 | 2σ: 0.25 / 0.45 / 0.48 | 2σ: 0.39 / 0.54 / 0.53 |
| I3 stuck | 1 / 3 / 6 / 12 h | 0.03 / 0.02 / 0.07 / 0.13 | 0.04 / 0.04 / 0.14 / 0.25 | 0.05 / 0.03 / 0.08 / 0.22 | 12 h: −0.03 / 0.12 / 0.07 | 12 h: 0.38 / 0.48 / 0.44 |
| I4 drift | 1 / 2 / 3 / 4 σ | 0.17 / 0.32 / 0.70 / 0.96 | 0.29 / 0.64 / 0.89 / 0.99 | 0.29 / 0.59 / 0.96 / 1.00 | 3σ: 0.48 / 0.63 / 0.69 | 3σ: 0.76 / 0.81 / 0.81 |
| I5 context | 1 / 3 h | 0.09 / 0.11 | 0.08 / 0.15 | 0.06 / 0.13 | ≤ 0 for all | 0.03–0.06 |

P\*'s PR-AUC is below M for I1, I2 and I4 at every magnitude; P2 is within ±0.07 of M in PR-AUC and excess recall.

**H1 — in-band I2 (355 events, paired, 95 % bootstrap CI over events).**

| Variant | Recall | Excess over null | Excess − excess M (paired) |
|---------|--------|------------------|----------------------------|
| P\* | 0.11 (0.08–0.14) | 0.02 (−0.01–0.04) | −0.07 (−0.10 – −0.04) |
| P2 | 0.20 (0.16–0.25) | 0.11 (0.07–0.16) | +0.03 (−0.00–0.06) |
| M | 0.19 (0.15–0.23) | 0.09 (0.05–0.12) | — |
| G | 0.08 (0.05–0.11) | −0.03 (−0.05 – −0.01) | — |

## H3 — does the T²/SPE split separate states, and is the explanation right?

**Which statistic raises the first alarm** (detected injected events, share SPE-dominated):

| Type | P\* | P2 |
|------|-----|-----|
| I1 spike | 0.87–1.00 | 0.72–0.88 |
| I2 correlation break | 1.00 | 0.54–0.66 |
| I3 stuck | 1.00 | 0.40–0.80 |
| I4 drift | 0.87–1.00 | 0.58–0.78 |

SPE does not single out correlation breaks: with P2, I2 alarms are *less* often SPE-dominated than I1 spikes or I4 drifts; with
P\* almost everything is SPE because T² has no tail.

**Attribution (top-1 at the first alarm, detected single-variable events I1/I2/I4):**

| Variant | Events | Top-1 (as used) | SPE-dominated | T²-dominated |
|---------|--------|-----------------|---------------|--------------|
| P\* | 542 | 0.75 | 0.66–0.89 | 0.44 |
| P2 | 705 | 0.29 | 0.05–0.16 | 0.63–0.98 |
| M (RBC on D²) | 734 | 0.86 | — | — |
| G | 612 | 0.90 | — | — |

**P2's SPE attribution is undefined, not just poor.** With k = p − 1 the residual space is a single direction p₃, so
RBC_j(SPE) = (p₃ᵀz)² for every j (spread across variables < 10⁻¹¹ in the check): reconstructing *any* one variable removes the
whole SPE, and the top-1 is decided by rounding noise.

**H3 is not supported** at p = 3: (a) SPE does not isolate correlation breaks; (b) attribution is worse than RBC on D²; (c) the
split costs detection at the PRESS-selected k (P\*) and at best breaks even (P2).

## Failure cases

- **Unweighted SPE dilutes breaks.** With k = 1, SPE = t₂² + t₃² adds the large-variance PC2 (λ₂ 0.7–1.1) to the small-variance PC3
  (λ₃ 0.2–0.6) on equal terms; a break along PC3 is diluted. D² weights t₃ by 1/λ₃ — which is why M is more sensitive.
- **Wasted α.** T² on a tail-less PC1 never alarms, but Bonferroni still spends α/2 on it.
- **Rank-one residual.** At k = p − 1, SPE alarms cannot be attributed.
- **PRESS optimises the wrong target** for monitoring when there is no low-dimensional structure.
- I3, I5 at the null level, slow I4, the HumDef-only real fault — as for M.

## For the next methods

- PCA-MSPC is the right tool when p is large and X is near a low-dimensional subspace. Neither holds here (p = 3, eigenvalues
  48–57 / 24–37 / 7–21 %). Static global models are exhausted: M (method 02) is the reference.
- **05 regime-conditional / 06 residual-based** remain the routes to narrow "normal" — conditioning on regime or context, not
  re-projecting the same three dimensions.
- If a later branch builds a residual vector from many context-driven predictions (larger p), T²/SPE splitting may become
  meaningful again; keep `pca_mspc.py` as the tool for that.
