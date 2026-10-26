# Progress

> Lives on `main` only. Framing: [`PROJECT.md`](PROJECT.md) · How: [`METHODOLOGY.md`](METHODOLOGY.md) · Experiments: [`LABBOOK.md`](LABBOOK.md)

## Status board

| Phase / branch | Status | Protocol | Result summary |
|----------------|--------|----------|----------------|
| Framing (`PROJECT.md`) | ✅ v0.5 | — | v0.2 revised after EDA step 1; v0.3 after the final comparison (H1–H4 verdicts, D23, §11); v0.4 after the post-review checks (H5/H6, D25–D27, §11.2–11.5) |
| Phase 0 — EDA (`main`) | ✅ complete (8/8) | — | Step 1: `data/DATA_DICTIONARY.md` · Step 2: `src/greenhouse_ad/clean.py` · Step 3: blocked split (D10), logit RH (D11) · Step 4: buffer, 5-min step (D12) · Step 5: regimes (D13), `humdef_mismatch` (D14), pipes = C · Step 6: regime models do not fix calibration; end-of-season wind-down (D15) · Step 7: `physics.py`, risk window RH > 90 % ≥ 4 h (D16) · Step 8: per-compartment models (D17), start-up excluded from fitting (D18) |
| Shared pipeline + `protocol-v1` (`main`) | ✅ frozen 2026-10-25 | `protocol-v1` | `io`, `clean`, `features` (X, fit mask, context), `splits`, `physics`, `metrics` (calibration + detection), `injection` (I1–I5), `detectors/base.py` (protocol); injection check EXP-2026-10-25-005 |
| `method/01-univariate-baseline` | ✅ merged into `main` (PR #1) | `protocol-v1` | Primary G: test 0.45–0.88 % at α = 1 %; real faults 6/7; I1 0.16→1.00; in-band I2 at chance (H1 premise); I3/I5 at chance; regime bands ≈ 3× over nominal (EXP-2026-10-25-006) |
| `method/02-mahalanobis` | ✅ merged into `main` (PR #2) | `protocol-v1` | Primary M: test 0.29–1.07 % at α = 1 % (conservative, test D² below χ²₃); real faults 6/7; in-band I2 0.19 vs G 0.08 (paired +0.11, H1 supported, small effect); H2 not supported; validation thresholds rejected (D15) (EXP-2026-10-25-007) |
| `method/03-robust-mcd` | ✅ merged into `main` (PR #3) | `protocol-v1` | Negative: MCD drops 10–16 % of training rows, concentrated in day regime / midday / spring (normal is a mixture, not contaminated); R75 test 0.57–5.59 % at α = 1 % (mean 2.5 %), R50 9.2 %; in-band I2 excess vs M +0.03 (CI −0.01–0.07); real faults 6/7 (EXP-2026-10-25-008) |
| `method/04-pca-mspc` | ✅ merged into `main` (PR #4) | `protocol-v1` | H3 not supported: PRESS selects k = 1 (no low-dim. structure); calibrated (test mean 0.51 %); P\* detects less than M (in-band I2 excess −0.07 vs M), P2 ≈ M; SPE does not single out I2; attribution 0.75 vs M 0.86; SPE unattributable at k = p − 1 (EXP-2026-10-25-010) |
| `method/05-regime-conditional` | ✅ merged into `main` (PR #5) | `protocol-v1` | Primary Ra (per-regime Gaussian, empirical tail): I5 excess 0.40 but test 1.91 % at α = 1 % (regime-only does not restore calibration). Context regression Rc (regime + diurnal + weather): calibrated 0.84 %, real faults 7/7, I5 excess 0.20, in-band I2 +0.09 vs M, attribution 0.90 → best so far. GMM 19–24 comp., 2.5 % (EXP-2026-10-25-012) |
| `method/06-residual-based` | ✅ merged into `main` (PR #6) | `protocol-v1` | Primary VARX(6) calibrated (test 0.92 % at α = 1 %), unaffected by wind-down; χ² 4.6 % (tails, not dependence); a change detector — I2–I5 recall from injection edges (interior excess ≈ 0) → D22. Static S with set-points: best PR-AUC so far, in-band I2 +0.12 and I5 +0.25 vs Rc, 1.23 % (EXP-2026-10-25-013) |
| `method/07-mewma` | ✅ merged into `main` (PR #7) | `protocol-v1` | Primary E (MEWMA λ = 0.05 on S): interior I3 0.24 / I4 0.70 — best persistent-fault detection (vs S +0.09 / +0.32); 0.19 notifications/day; test 1.31 %, validation 4.4 % with wind-down; spikes and short faults missed (4/7). E-0.2: 1.07 %, 7/7, best PR-AUC on I2/I3/I5. Textbook Σ_Z off by 10³–10⁵; MCUSUM on S never resets (EXP-2026-10-25-014) |
| `method/08-benchmarks` | ✅ merged into `main` (PR #8) | `protocol-v1` | White-box methods better: primary IF-C nearly blind (0/7 real faults, PR-AUC 0.20); best benchmark AE-C 7/7, PR-AUC 0.51, wins only I4 vs S (+0.08) and is below E-0.2 there; S best mean PR-AUC 0.58 (EXP-2026-10-25-015) |
| Final comparison (`main`) | ✅ evaluated 2026-10-25 | `protocol-v1` | 15 detectors incl. 3 combinations; E-0.2 top group in 5/6 categories (not spikes), 1.07 %, 7/7, 0.27 notif./day; S best PR-AUC; combinations do not dominate; H4 not supported; D23: E-0.2 recommended (EXP-2026-10-25-016) |
| Post-review checks (`main`) | ✅ 2026-10-26 | `protocol-v1` | Literature (D24); set-point leakage: 2 feedback set-points, E-0.2-exo stays top (D25); robustness: chronological 7–41 % at 1 %, transfer context models 11–37 % — scope note (D26); selection stable 98 %; confirmatory test kept as a perspective (D27) (EXP-2026-10-26-002 … -005) |
| Walk-forward (`main`) | ✅ 2026-10-26 (D28–D32) | `protocol-v1` | H7 refuted: weekly refit on 4 weeks → E-0.2-exo 7.5 % at 1 % (chronological 40.6 %, blocked 1.08 %), detection kept (5/6 top groups); only G calibrated; training-tail thresholds saturate out of sample. H8 (out-of-sample thresholds) supported: E-0.2-exo 1.73 % on test weeks, 5/6 top groups — but 2.7 % over all weeks and 0/4 real faults |
| Reports (`main`) | ✅ 2026-10-26 (D30) | — | `FULL_REPORT.md` (single source) → `REPORT.md` (`scripts/build_report.py`); 15 figures from `notebooks/11_report-figures/` |

### EDA checklist (`METHODOLOGY.md` §3)

- [x] 1 Data inventory → `data/DATA_DICTIONARY.md` (**gate**: revise `PROJECT.md` §4) — 2026-10-24
- [x] 2 Data quality → cleaning rules (`clean.py`, `DATA_DICTIONARY.md` §7) — 2026-10-24
- [x] 3 Univariate distributions → candidate bands; blocked split (D10), logit RH (D11) — 2026-10-24
- [x] 4 Temporal structure → gap-buffer length, resampling step (D12) — 2026-10-24
- [x] 5 Actuator response → regime definition sun × lamps (D13); pipes = context (D6); `humdef_mismatch` rule (D14) — 2026-10-25
- [x] 6 Multivariate structure → Mahalanobis assumption diagnostics; wind-down kept in validation + sensitivity check (D15) — 2026-10-25
- [x] 7 Physics features (VPD, dew point) → `physics.py`; risk window RH > 90 % ≥ 4 h (D16; RH limit sourced, duration a proxy) — 2026-10-25
- [x] 8 Compartment comparison → per-compartment models (D17); start-up excluded from fitting (D18) — 2026-10-25

## Next actions

1. ~~User decision: D19~~ → approved 2026-10-25; `METHODOLOGY.md` §2.3–2.4 updated, §2 frozen (v1.0), tag `protocol-v1`.
2. ~~Create the eight method branches~~ → created 2026-10-25 from `protocol-v1` (local; not yet pushed).
3. ~~`method/01-univariate-baseline`~~ → evaluated 2026-10-25 (EXP-2026-10-25-006); merged into `main` via PR #1 (D5).
4. ~~`method/02-mahalanobis`~~ → evaluated 2026-10-25 (EXP-2026-10-25-007); merged into `main` via PR #2 (D5).
5. ~~`method/03-robust-mcd`~~ → evaluated 2026-10-25 (EXP-2026-10-25-008); merged into `main` via PR #3 (D5). Answer: no — the
   robust Σ̂ rejects normal daytime/spring operation.
6. ~~`method/04-pca-mspc`~~ → evaluated 2026-10-25 (EXP-2026-10-25-010); merged into `main` via PR #4 (D5). Answer: no — H3
   not supported; static global models exhausted, M (method 02) stays the reference.
7. ~~Check the Automatoes week 2020-01-19 → 01-26~~ → CO₂-enrichment trial (set-point 1000 ppm, 01-21 12:30 → 01-27 14:05 UTC),
   not a fault (EXP-2026-10-25-009); D20 approved 2026-10-25: kept in training, no protocol change.
8. ~~Narrow the day/season structure before branch 05~~ → structure check 2026-10-25 (EXP-2026-10-25-011): carried by regime,
   diurnal harmonics, instantaneous weather and set-points (all in context); new season features add nothing; conditioned
   residuals are heavy-tailed. D21 approved 2026-10-25: `features.diurnal` added (shared helper; no protocol change); `main`
   merged into branches 05–08.
9. ~~`method/05-regime-conditional`~~ → evaluated 2026-10-25 (EXP-2026-10-25-012); merged into `main` via PR #5 (D5). Primary Ra
   not calibrated; context regression Rc calibrated and best so far.
10. ~~`method/06-residual-based`~~ → evaluated 2026-10-25 (EXP-2026-10-25-013); merged into `main` via PR #6 (D5). VARX = change
    detector; S (static + set-points) = best state detector; D22 interior check and `greenhouse_ad.tails` added on `main`.
11. ~~`method/07-mewma`~~ → evaluated 2026-10-25 (EXP-2026-10-25-014); merged into `main` via PR #7 (D5). MEWMA on S = best
    persistent-fault detector; E-0.2 best compromise.
12. ~~`method/08-benchmarks`~~ → evaluated 2026-10-25 (EXP-2026-10-25-015); merged into `main` via PR #8 (D5). White-box
    methods better than the black-box benchmarks. **All eight method branches merged.**
13. ~~Final comparison on `main` (D5)~~ → 2026-10-25 (EXP-2026-10-25-016; `reports/final-comparison/RESULTS.md`).
    D23 approved 2026-10-25: E-0.2 recommended, K-SE as the spike-sensitive alternative.
14. ~~`PROJECT.md` v0.3~~ → 2026-10-25: verdict column for H1–H4, branch outcomes, updated facts (D6/D8/D9/D10/D12/D14/D16/D22),
    §11 Outcome with the D23 recommendation.
15. ~~Literature TODO~~ → 2026-10-26 (EXP-2026-10-26-002): Prenger & Ling VPD limits read first-hand (AEX-804-01: < 0.43 /
    < 0.20 kPa; an extension fact sheet that names no studies); Baptista et al. duration classes still inaccessible (repository
    PDFs = first page only; needs the publisher full text). VPD < 0.2 kPa windows are a stricter subset of D16; H4 unchanged.
    **D24 approved** 2026-10-26 (VPD < 0.2 kPa ≥ 4 h as a secondary H4 window): `physics.RISK_VPD`, `physics.vpd_risk_windows`.
16. ~~**Post-review fixes (review 2026-10-26) — order 17 → 18 → 19**~~ → closed 2026-10-26 with `PROJECT.md` v0.4 (D24–D27): 17 can change the recommended detector; the confirmation
    in 19c needs the final choice frozen. Each step gets a lab-book entry with a falsifiable hypothesis declared before running;
    decisions are logged as D24…; everything stays under `protocol-v1` except 17c (supplementary metric, like D22). Close with
    `PROJECT.md` v0.4 (§11, limits §11.4).
17. ~~**Set-point leakage check (review issue 1).**~~ → 17a/17b done 2026-10-26 (EXP-2026-10-26-003,
    `notebooks/00_protocol/04_setpoint_leakage.ipynb`): prior refuted — 9 of 11 `*_vip` exogenous in every compartment, feedback only
    Automatoes `window_pos_lee_vip` and Digilog `co2_vip`; E-0.2-exo stays in the top group (5/6, 1.08 %, 7/7); leakage upper bound
    ≈ +0.02 on I2 / in-band I2, ≈ 0 elsewhere. 17c not run (no feedback set-point left to perturb). **D25 approved** 2026-10-26; note added to
    `reports/final-comparison/RESULTS.md` and `METHODOLOGY.md` §2.1. Original plan: S and E-0.2 condition on the 11 `*_vip` (`features.SETPOINT_COLS`), including
    `window_pos_lee_vip` and the vent set-points, although vents and pipes were excluded as feedback (D6, D13). Synthetic
    injection changes X but not the context, so feedback set-points still reflect the true climate (detection inflated); in a
    real sensor fault the controller reads the faulty value and the set-points follow it (fault masked). `ReadMe.pdf` only
    describes the `*_vip` as "realised set-points" — their inputs must be established from the data.
    - a. **Classify each `*_vip`** as exogenous or feedback. Prior, written down before testing: feedback — `dx_vip`,
      `t_ventlee_vip`, `t_ventwind_vip`, `window_pos_lee_vip`; likely feedback — `t_rail_min_vip`, `t_grow_min_vip`;
      uncertain — `co2_vip` (often lowered when vents open); likely exogenous — `t_heat_vip`, `assim_vip`, `scr_enrg_vip`,
      `scr_blck_vip`. Response test: regress vip_t on diurnal harmonics + regime + weather + own lag, then add X lags
      t−1…t−6; incremental R² with block-bootstrap 95 % CI; cut-off declared before running (e.g. ΔR² > 0.01 and CI
      excluding 0). Qualitative check on Reference real faults where the controller read the faulty sensor (2020-01-30 Tair
      dropout, heating pipe reacted); `humdef_mismatch` events excluded (the controller saw other values than logged).
    - b. **Ablation** of S and E-0.2 with all / exogenous-only / no set-points. Choosing context columns is a detector setting
      (Rc already uses a subset) → no tag bump. Gap all − exogenous-only per anomaly category = upper bound on the leakage gain.
      Decision rule (declared): switch the recommendation to the exogenous-only variant in any case; if it stays in the top
      group, D23 stands with a note; if it drops clearly, revise the H1 evidence and D23.
    - c. *Optional:* **closed-loop injection** — for I1/I3/I4 also perturb the feedback set-points with the response model
      from 17a, mimicking what a real controller does; reported as a supplementary metric (like D22), not a protocol change.
18. ~~**Robustness runs promised in `METHODOLOGY.md` §2.2 (review issue 3)**~~ → done 2026-10-26 (EXP-2026-10-26-004,
    `notebooks/10_robustness/`, `reports/robustness/RESULTS.md`; shortlist with V-exo instead of V, D25 logic). Chronological:
    every detector miscalibrated (G 23.6 %, E-0.2-exo 40.6 %, V-exo 7.3 % at α = 1 %; wind-down not the cause); H5 refuted for the
    state models (2/8 pairs, V-exo only). Transfer: off-diagonal median G 1.6 %, M 2.5 %, V-exo 1.5 %, Rc 10.9 %, S-exo 32 %,
    E-0.2-exo 37 %; H6 partly (calibration V-exo, detection Rc). Weekly-refit variant not run. **D26 approved** 2026-10-26 (scope note; H5/H6 verdicts go into
    `PROJECT.md` v0.4). Original plan: — so far only `splits.chronological_split` exists, and
    cross-compartment transfer was only studied in EDA 08. Add a `split=` parameter to `evaluate.load` (shared code; the runs are
    already declared in §2.2 → no tag bump). Shortlist, one per family + baseline: G, M, Rc, S (exogenous-only, from 17),
    V, E-0.2, AE-C.
    - a. **Chronological split** (train on the past, test on the future): same injection taxonomy and seeds; σ and thresholds
      from the chronological training rows. Expected: all detectors miscalibrated by drift (EDA 03: 2–27 % at 1 %).
      H5 (declared): context-conditioned models degrade less than global ones, because set-points and weather absorb the
      seasonal change. Output: weekly false-alarm rate over the test period per detector (drift curve) + detection excess.
      *Optional:* weekly-refit variant, labelled as a method choice.
    - b. **Cross-compartment transfer**: fit on A, evaluate on B, all 6 × 5 pairs, using B's own injected copies with the
      protocol seeds (diagonal = main results). H6 (declared): context models transfer better than global ones — open, since
      set-points encode each team's strategy. Output: 6 × 6 heatmaps (false-alarm rate, detection excess) per detector.
    - Fallback if not run: move both to future work in `METHODOLOGY.md` §2.2 and `PROJECT.md` §11.4.
19. ~~**Recommendation selected on test data (review issue 2).**~~ → 2026-10-26: **a** stated in D23,
    `reports/final-comparison/RESULTS.md` and `PROJECT.md` §11.2; **b** selection-stability bootstrap (EXP-2026-10-26-005,
    `notebooks/09_final-comparison/02_selection_stability.ipynb`): rule R selects E-0.2 in 98.2 % / E-0.2-exo in 98.0 % of 2000
    replicates — stable; **c** kept as a perspective (user decision, D27; `PROJECT.md` §11.5). Original plan: E (λ = 0.05) was the declared primary; E-0.2 was selected after
    seeing test results among 15 candidates (validation unusable for thresholds because of the wind-down, D15).
    - a. **State it explicitly** in D23, `PROJECT.md` §11.2 and `reports/final-comparison/RESULTS.md`.
    - b. **Selection-stability bootstrap**: write the selection rule down (e.g. calibrated, ≥ 6/7 real faults, top group in the
      most categories), re-apply it in each bootstrap replicate (compartment × week-block clusters and events), report how often
      the recommended detector is selected.
    - c. **Confirmatory test on unseen data**: before downloading, freeze detector, λ, α, context columns, fitting and cleaning
      rules and the allowed adaptations (column mapping, time-zone handling) in tag `confirm-v1`, with written *relative*
      predictions (calibration interval around 1 %, rankings such as E-0.2 > M on in-band I2 — not absolute recall); evaluate
      once. Candidate: AGC 1st edition (2018, cucumber, same Bleiswijk facility, 6 compartments incl. a growers' Reference,
      CC0, ≈ 9 MB; column names to verify). Alternatives: 4th edition (2024, dwarf tomato, six teams, 5-min climate; licence
      not stated on the record), 3rd edition (2021–22, lettuce). A miss may reflect domain shift (crop, season), not overfitting.

20. **Walk-forward evaluation (D28)** — `src/greenhouse_ad/walkforward.py` (weekly-refit wrapper over the `Detector` protocol)
    + tests; `notebooks/10_robustness/03_walk_forward.ipynb`; section (c) of `reports/robustness/RESULTS.md`; H7 verdict → D29,
    `PROJECT.md` v0.5. Lab book: EXP-2026-10-26-006.
    → run 2026-10-26: **H7 refuted** — E-0.2-exo keeps its detection profile (top group 5/6, 4/4 scoreable real faults) but alarms
    7.49 % at α = 1 % (≈ 1.6 notifications/day); only G is calibrated (one top group). The declared rule does not cover this
    case → **D29: option A** (user, 2026-10-26) — H8 out-of-sample thresholds declared as D31; `PROJECT.md` v0.5 waits for H8.
20b. **Out-of-sample thresholds (D31, H8)** — `OutOfSampleThreshold` in `src/greenhouse_ad/walkforward.py` + tests;
    `notebooks/10_robustness/04_oos_thresholds.ipynb`; section (d) of `reports/robustness/RESULTS.md`; outcome D32.
    Lab book: EXP-2026-10-26-007.
    → run 2026-10-26: **H8 supported as declared** (E-0.2-exo 1.73 % on test weeks 9/14/19, top group 5/6); caveats: 2.69 % over
    all scored weeks, 0/4 real faults (one bad week inflates the 4-week quantile). **D32: option 1** (user, 2026-10-26);
    `PROJECT.md` v0.5 (H7, H8, §11.2 headline, lesson 7, limits, perspectives).
21. ~~**Reports (D30), after 20:**~~ → 2026-10-26: `notebooks/11_report-figures/01_figures.ipynb` → 15 figures in `reports/figures/`
    (fig01–fig12 in text order, figA1–A3 appendix); `FULL_REPORT.md` (single source: 9 sections + appendices A–G, theory notes as
    GitHub alerts); `REPORT.md` generated by `scripts/build_report.py` (`--check` for staleness; `tests/test_build_report.py`).
22. HTML pages for the portfolio from the reports (pandoc ≥ the version with `markdown+alerts`, or a filter for the note blocks;
    pandoc 3.1.3 renders the math but shows `[!NOTE]` as text).

## Decision log

| ID | Date | Decision | Rationale | Alternatives considered |
|----|------|----------|-----------|-------------------------|
| D1 | 2026-10-24 | Primary data = Autonomous Greenhouse Challenge, 2nd edition (WUR, 2019) | Real coupled climate + actuator data, 6 compartments, CC0, small | 3rd edition (lettuce, 2022); physics-based simulator |
| D2 | 2026-10-24 | Tikrit "Advanced IoT Agriculture" dataset not used | No climate variables or timestamps; 30,000 rows = 18 base points + Gaussian jitter (n_eff = 18, p = 12) | Use as toy for Mahalanobis mechanics |
| D3 | 2026-10-24 | Workflow: docs + EDA + shared pipeline on `main`; one branch per method, created from tag `protocol-v1` | Identical evaluation protocol across methods; docs conflict-free | Branches from the start |
| D4 | 2026-10-24 | Outdoor weather = conditioning context, not monitored variable | Glasshouse is ventilated, not closed | Monitor all variables jointly |
| D5 | 2026-10-24 | Finished method branches are merged back into `main` | Single final benchmark run on `main` with all detectors | Keep branches separate, compare reports |
| D6 | 2026-10-24 | Monitored X = {Tair, Rhair (as logit, D11), CO2air}; actuators incl. heating-pipe temperatures, computed light, `*_vip`, weather = context C; `HumDef` = cross-check only (approved 2026-10-25 after EDA 05: pipes are controller outputs → C) | No indoor light/airflow sensor; HumDef ≈ f(Tair, Rhair); actuators are bounded/discrete (non-Gaussian) | Put actuators and Tot_PAR into X too (simpler, but mixes controls with states) |
| D7 | 2026-10-24 | Cleaning flags faulty values instead of deleting them | They are real anomalies → real-fault test set | Drop them |
| D8 | 2026-10-24 | All cleaned data indexed in **UTC** (`clean.to_utc`); local time derived only where control schedules matter | Logger clock changes CET→CEST inside an outage, not at the legal time; UTC is unambiguous and aligns with solar geometry | Keep naive local labels; shift only the post-switch part |
| D9 | 2026-10-24 | QC reasons in three kinds — **hard fault** (`out_of_range`, `glitch`, `halo`), **censored** (`ceiling`), **suspect** (`co2_spike`). Fitting excludes all flagged rows; the real-fault test set uses hard faults only | Suspect spikes may be real dosing plumes; censored values are real but unknown | One boolean flag without reasons; generic spike detector (rejected: flags hundreds of real control transients) |
| D10 | 2026-10-24 | Replace the chronological 60/20/20 split by a **blocked split**: 7-day blocks train-train-train-val-test repeated, buffers around val/test blocks (length from step 4); keep a chronological "train past → test future" run as a separate robustness experiment | Chronological split: clean test data (late Apr–May) exceed training 99 % bands 2–27 % of the time (nominal 1 %) because season and strategies drift; every method would look miscalibrated for a reason H2 does not test. Blocked: median 0.0–2.3 % | Chronological split (realistic deployment, but confounds H2); set-point-relative variables (only partly remove drift); periodic refitting (a method choice, not a protocol) |
| D11 | 2026-10-24 | Monitor `logit(Rhair/100)` instead of `Rhair` | RH bounded at 100 % → skew −1.1 to −2.2; logit gives skew −0.1 to −1.0 and nominal tail rate for Gaussian bands (median 0.28 % vs 0.33 % nominal) | Raw RH with quantile bands; VPD / humidity deficit (derived, step 7) |
| D12 | 2026-10-24 | Gap buffer = **1 day** each side of val/test blocks; keep the **5-min** step (no resampling); report every rate metric with a **block-bootstrap** 95 % interval (resampling whole days and whole weekly blocks) | Anomaly memory ρ < 0.1 within 2.6–4.1 h; buffers 0–3 days change exceedance ≤ 0.5 pp; at 15/30 min the Tair faults drop from 7× to 1.7× / < 1× above normal noise; alarm runs give n_eff ≈ 200–1,800 per compartment, week-block CIs ≈ 10× i.i.d. | Buffer ≥ 3 days (train share 58 → 47 %, no measurable gain); 15-min means (lose faults); i.i.d. binomial intervals (far too narrow) |
| D13 | 2026-10-25 | Regimes = **sun × lamps** (night, night+lamps, day, day+lamps); sun = `Iglob` > 10 W/m², lamps = `AssimLight` > 0. Vents, heating and screens are context for residual models, not regime labels | EDA 05: explains a median 63 / 27 / 21 % of Tair / logit RH / CO₂ variance (hour of day: 61 / 33 / 29 % with 24 classes); within-regime correlations change sign; both variables exogenous or scheduled, while vents/pipes react to X in the same 5-min step (conditioning on them would condition on the anomaly) | Sun only (misses CO₂/dosing); lamps only (misses Tair/RH); add heating/vents/blackout (feedback); hour of day (24 classes, same information for Tair); GMM-discovered regimes (kept as variant (b) of branch 05) |
| D14 | 2026-10-25 | New hard-fault QC reason `humdef_mismatch`: \|HumDef − `humidity_deficit`(Tair, Rhair)\| > 0.5 g/m³ → Tair and Rhair flagged (+ halo). Implemented in `clean.py` | HumDef is computed by the process computer from its own T/RH; it matches the logged values to rounding (≤ 0.07 g/m³) in all AI compartments. Disagreement = logged values are not what the controller saw. Catches Q11 (2020-01-08) and 2019-12-16; Reference real-fault events 6 → 7, rows 43 → 109; no flags elsewhere | Linear-ramp rule (fits only this one event); leave Q11 unflagged (it would contaminate fitting and miss a real fault in the test set) |
| D15 | 2026-10-25 | **Keep** the final partial block (block 23, 2020-05-24 23:00 → 05-29 UTC, end-of-season CO₂ wind-down) in validation — no split change. Every method also reports calibration **without** it as a sensitivity check (`splits.wind_down_mask`) | EDA 06: four teams cut CO₂ enrichment in the last 1–2 weeks (daytime CO₂ 600–800 → ≈ 400–470 ppm); block 23 has 7.6–36.7 % exceedance at α = 1 % vs 0–4 % elsewhere and inflates empirical 99 % thresholds up to 1.9× χ²₃; without it the global model is near nominal (0.42–1.23 %). Keeping it is honest about deployment (strategies do change); the sensitivity check keeps the effect visible instead of hiding it | Separate `end` role excluded from validation (proposed, not chosen); per-compartment cut-off from the first CO₂ set-point drop; end the dataset on 15 May |
| D16 | 2026-10-25 | H4 risk window = a run of **RH > 90 %** lasting **≥ 4 h** (unflagged rows; a missing or flagged row breaks the run; `physics.risk_windows`); always reported with sensitivity D = 1, 2, 6 h. VPD-based windows: TODO until a primary source is verified | RH > 90 %: Baptista et al. 2011/2012 (grey-mould risk levels for greenhouse tomato defined by duration of RH > 90 %) and NC State Extension (keep RH < 90 %). 4 h: lower bound of the 4–6 h free-water infection period (NC State) — a labelled proxy, since RH > 90 % does not imply free water and Baptista's duration classes could not be read. EDA 07: windows on 20–69 % of days, 5.5–21.7 % of time, present in every split set | VPD < 0.2 / < 0.43 kPa (Prenger & Ling; only secondary citations); D = 6 h (upper bound; 3–8× fewer windows than 1 h); no duration (any RH > 90 % row) |
| D17 | 2026-10-25 | **One model per compartment** — every detector is fitted and evaluated on its own compartment; compartments are combined only at the metric level (§2.4). Fit-on-A / evaluate-on-B stays a robustness study (§2.2) | EDA 08: levels, spreads and correlations differ by strategy (ρ(T, CO₂) −0.25 … +0.26); a borrowed model alarms 0.07–28 % instead of ≈ 1 % (own 0.42–1.23 %); Reference does not transfer to AI compartments (0.07–10.8 %) or back (0.77–13.6 %); pooled models look calibrated (0.09–1.80 %) only because Σ̂ is wider — faults must be 1.15–1.67× larger to be detected | Pooled over all six; pooled over the AI teams; shape-pooled (own mean/sd, pooled correlation: 1.06–1.45× sensitivity loss); Reference as the normal model |
| D18 | 2026-10-25 | Exclude the **start-up weeks** (before 2019-12-30 23:00 UTC, i.e. 16–30 Dec local) from fitting — fit mask only, rows stay in the data (D7); `features.START_UP_END`, `fit_mask(exclude_start_up=True)` | EDA 08: atypical (1.7–29.7 % exceedance under a model without them), widen Σ̂ by up to 1.85× in one direction, lie entirely in training blocks 0–1 so no held-out week resembles them; held-out calibration stays near nominal (0.38–1.55 % vs 0.42–1.23 %). Cost: 15.6 % of training rows | Keep them (wider, less sensitive models); cut later, e.g. 8 Jan (the RH ramp continues into January — removes more training data for a soft boundary); per-compartment cut-offs |
| D19 | 2026-10-25 | Injection and detection parameters (`injection.py`, `metrics.py`). Per compartment (D17): one injected copy of the test set per type × magnitude, ≤ 20 events, ≥ 12 h apart, only on test ∩ unflagged rows, seeds `copy_seed(compartment, kind, magnitude)` from 0; σ = training sd of the variable. **I1** spike ±k·σ, k ∈ {2, 3, 4, 6}, 1–3 steps · **I2** correlation break: 3-h segment of one variable copied from the same clock time ±1–14 days, same regime ≥ 90 %, minimum RMS break k ∈ {0.5, 1, 1.5, 2} σ · **I3** stuck at the last value for {1, 3, 6, 12} h · **I4** linear ramp to ±k·σ over 24 h, k ∈ {1, 2, 3, 4} · **I5** night segment of {1, 3} h replaced by the opposite lamp state at the same clock time ±1–14 days. Detection: an event counts if an alarm falls in [start, end + 1 h]; recall always reported with its null control (same windows on clean data); false alarms per day = alarm runs per day; attribution = top-1 contribution at the first alarm (single-variable events); I2 results reported with the share of injected values outside the training 99 % band | EXP-2026-10-25-005: I1/I4 grids span recall ≈ null → 1.00; I3/I5 invisible to single-step context-free detectors (their target branches); first I2 (segment length as magnitude, ±7 d) gave breaks ≈ 0.6σ and chance-level recall → redesigned: Mahalanobis 0.60 vs univariate 0.33 at 2σ (null ≈ 0.1); but large breaks leave the 99 % band in up to 17 % of rows | σ of the deseasonalised anomaly (EDA 04) instead of total sd (smaller σ → much smaller injections; harder to compare across methods that model the daily cycle differently); I2 by segment length (rejected: invisible); I2 constrained to stay inside the band (only small breaks remain); tolerance 0 h (penalises smoothing methods) or 4 h (more chance hits) |
| D20 | 2026-10-25 | **Keep** the Automatoes CO₂-enrichment week (`co2_sp` 1000 ppm, 2020-01-21 12:30 → 01-27 14:05 UTC; 1,747 training rows) in the fit mask — no protocol change | EXP-2026-10-25-009: the rows the MCD rejects (method 03) are set-point-driven — CO2air tracks `co2_vip` with the usual offset (42 ppm), no QC flag, Tair/RH unremarkable, other compartments unchanged. Flag-don't-delete (D7) targets faults; strategy changes are kept elsewhere (D15). Excluding it narrows Automatoes σ(CO₂) 156 → 138 ppm and moves test calibration 0.57 → 1.16 % (still within CI) | Exclude the episode from fitting (needs a general strategy-change rule for all compartments, `protocol-v2`, re-run of methods 01–03); flag it as a new QC kind (it is not a fault) |
| D21 | 2026-10-25 | Add **no** season features to `features.context`; add one shared helper `features.diurnal(index)` (sin/cos of the UTC hour, harmonics 1–2) for branches 05/06. No protocol change | EXP-2026-10-25-011: day/season structure is carried by existing context — det ratio regime 0.175 → + diurnal 0.084 → + weather 0.044 → + set-points 0.008; daylight_24h / iglob_24h / tout_24h add 0.006 and ≤ 0.02 R²; after weather conditioning the MCD rejects day and night equally (7.5 / 7.7 %), with set-points spring and winter too (8.3 / 7.8 %). Diurnal harmonics are the one ingredient not yet shared (regime → + diurnal halves the det ratio) | Add nothing (each branch derives harmonics from the index — risks inconsistent definitions); add the three season features anyway (no measurable gain; more columns to keep causal) |
| D22 | 2026-10-25 | Add a supplementary **interior check** to the evaluation harness: for events longer than 30 min, an alarm in [start + 15 min, end − 15 min] with its null on clean data (`metrics.interior_detection`, `evaluate` columns `interior_detected` / `interior_null`, summary `interior recall` / `interior null`). Not a detection rule; `protocol-v1` unchanged, methods 01–05 stand (chosen by the user: option a) | Method 06: one-step innovation detectors (VARX, Kalman) alarm at the spliced edges of I2/I5 (onset 70–83 %) and at the jump back after I3/I4, with interior excess ≈ 0, while static models detect the anomalous state (interior excess S +0.15 … +0.51). D19's injections therefore credit change detectors for event edges; the interior check makes this visible for branches 06–08 and the final comparison | (b) `protocol-v2` with blended injection edges or a revised detection rule (re-run of 01–06); (c) documented caveat only |
| D23 | 2026-10-25 | Recommend **E-0.2** — MEWMA (λ = 0.2) on the static context residual S (regime, UTC-hour harmonics, weather, set-points; Σ_Z and threshold from the training rows) — as the single detector for these data; **K-SE** (S ⊕ E-0.2) as the alternative when isolated spikes matter more than stuck sensors and drifts | **Selected on test data (stated 2026-10-26, review issue 2):** the declared primary of method 07 was E (λ = 0.05); E-0.2 was chosen after seeing the test results of 15 candidates, because validation could not be used for selection (wind-down, D15) — its numbers below are therefore optimistic (winner's curse); selection stability: EXP-2026-10-26-005. EXP-2026-10-25-016: E-0.2 is in the top group (overlapping 95 % intervals) for 5 of 6 categories — I2 0.41, in-band I2 0.34, I3 0.24, I4 0.64, I5 0.50 — and weak only on spikes (I1 0.42); calibrated 1.07 % (0.48–1.76); 7/7 real faults; 0.27 notifications/day; attribution 0.91. K-SE recovers spikes (0.83) but loses I3/I4 (0.16 / 0.45) at 0.72 notifications/day | S alone (best PR-AUC 0.57, top for I2/I5, but 1.34 notifications/day and weak on I3/I4); E (λ = 0.05: best I3/I4, but 4/7 real faults, I1 0.08); no single recommendation (trade-off table only) |
| D24 | 2026-10-26 | Keep D16 (RH > 90 % ≥ 4 h) as the primary H4 risk window; add **VPD < 0.20 kPa sustained ≥ 4 h** as a secondary definition (`physics.RISK_VPD`, reported with H4); do **not** use 0.43 kPa. The 4-h duration stays a labelled proxy | EXP-2026-10-26-002: Prenger & Ling AEX-804-01 read first-hand — "disease infection is most damaging below 0.20 kPa", "fungal pathogens survive best below 0.43 kPa" (fact sheet, studies not named); VPD < 0.43 kPa holds on 54–64 % of clean rows (normal operation); VPD < 0.2 kPa ⊂ RH > 90 % (93–100 % of its rows), windows 2.3–18.9 % of time; H4 ratio with VPD windows ≤ 1.31, no interval above 1. Baptista duration classes not accessible | Leave D16 alone and close the TODO (VPD only noted); replace D16 by the VPD window (stricter, but its source is weaker than the RH one); use both VPD limits as graded risk levels (0.43 kPa covers most of the season) |
| D25 | 2026-10-26 | Recommend **E-0.2-exo** — E-0.2 conditioned only on the set-points that are exogenous in its compartment (all 11 except `window_pos_lee_vip` in Automatoes and `co2_vip` in Digilog); D23 stands with this note; **S-exo** replaces S in the robustness shortlist (18) and the confirmatory test (19c); the K-SE alternative is rebuilt as S-exo ⊕ E-0.2-exo (not yet evaluated). 17c (closed-loop injection) not run | EXP-2026-10-26-003: response test on training rows (leave-one-week-out partial R² of X lags 1–6 beyond context + own lags; cut-off 0.01, interval > 0) — feedback in 2 of 55 varying pairs; Reference real faults: actuators react, set-points follow their schedule. E-0.2-exo top group in I2, in-band I2, I3, I4, I5, 1.08 % (0.48–1.79), 7/7, 0.27 notif./day → declared verdict "stays in the top group"; paired leakage all − exo +0.02 on I2 / in-band I2, ≈ 0 elsewhere; H1 unchanged (in-band I2 0.32 vs G −0.04) | Keep E-0.2 with all set-points (leakage small but measurable, and a feedback set-point would mask a real sensor fault); drop the two set-points in every compartment (exo6: −0.08 … −0.12 on I2, calibration 1.62 % — exogenous information lost); no set-points (E-0.2-none leaves the top group in 4 of 5 categories); run 17c anyway for the all-set-point variant |
| D26 | 2026-10-26 | **Keep the D23/D25 recommendation (E-0.2-exo) with an explicit scope:** valid for a detector fitted per compartment on data representative of the period it monitors — in deployment, refitted as season and strategy move; not for a model trained on earlier weeks or another compartment. Record **H5** (context models degrade less under drift) as *refuted for the state models* and **H6** (context models transfer better) as *partly supported, not for E-0.2-exo* in `PROJECT.md`; name V-exo as the drift- and transfer-robust change detector (blind to persistent states); weekly-refit variant → future work (`PROJECT.md` §11.4) | EXP-2026-10-26-004: chronological test rate at α = 1 % G 23.6 %, M 33.9 %, Rc 36.0 %, S-exo 30.5 %, E-0.2-exo 40.6 %, AE-C 10.5 %, V-exo 7.3 % (6.8–35.9 % without the wind-down); H5 pairs above 0: 2 of 8 (V-exo only). Transfer median off-diagonal G 1.6 %, M 2.5 %, V-exo 1.5 %, Rc 10.9 %, S-exo 32 %, E-0.2-exo 37 %; detection off-diagonal Rc 0.23 best. V-exo: I3/I4 interior excess ≈ 0 in every setting, so it cannot replace a state detector | Run the weekly-refit variant now, before deciding (answers whether refitting removes the drift; adds a method choice); recommend a pair E-0.2-exo + V-exo (V-exo as drift alarm — but it is a change detector with 2.3–10 notifications/day); switch the recommendation to V-exo (robust, but misses stuck sensors and drifts); no scope note (overstates what the blocked split shows) |
| D27 | 2026-10-26 | **Confirmatory test on unseen data (next action 19c) not run — kept as a perspective** (user decision). The plan stays written down for later: freeze detector (E-0.2-exo), λ, α, context columns, fitting and cleaning rules and the allowed adaptations in a tag `confirm-v1` before downloading; relative predictions (calibration interval around 1 %, E-0.2-exo > M on in-band I2); evaluate once; candidate AGC 1st edition (2018, cucumber, CC0) | User, 2026-10-26: "keep it as a perspective". 19b shows the choice is stable within these data (98 %, EXP-2026-10-26-005), and D26 already limits the claim to refitted, representative data; a new data set adds a domain shift (crop, season) that the robustness runs show the detectors do not survive without refitting | Run 19c now (download, column mapping, single evaluation); drop it entirely |
| D28 | 2026-10-26 | **Walk-forward evaluation (deployment estimate) — design declared before running.** Weekly refit at the start of every 7-day block (`splits.block_number`) from block 4 (2020-01-12 23:00 UTC — the first block with ≥ 13 days of fit-mask history after the start-up weeks, D18) to the last block; each week's model is fitted on the fit-mask rows of the trailing **4 weeks** (primary; 2 weeks, 8 weeks and expanding are reported, not used for selection), no gap; scoring starts 1 day before the week (chart and lag warm-up); score = the detector's score / its own `threshold(1 %)`, alarm = ratio > 1 (α = 1 % only). Context set-points that are quasi-constant in a window (one value on ≥ 99 % of its fit rows) are dropped from that week's model. Injected copies, events and seeds = `protocol-v1` (same test weeks → paired with the blocked results); calibration on the protocol test weeks (paired) and on all clean scored weeks (deployment number); real faults: 4 of 7 scoreable (28–31 Jan; the December and 8 January events precede the first model) — reported as such. Shortlist G, M, Rc, S-exo, V-exo, E-0.2-exo (all windows) and AE-C (primary window only, training tail — walk-forward has no validation set). **H7:** with the 4-week window, E-0.2-exo (i) is calibrated — pooled 95 % interval lower bound ≤ 1 % — and (ii) is in the shortlist's top group (rule R, step 2) in ≥ 4 of the 6 categories; refuted if either fails. Decision rule: H7 holds → headline "refitted weekly"; E-0.2-exo fails but another shortlisted detector passes both → the recommendation moves to it (revision of D23); none calibrated → negative headline, V-exo named as the robust change detector | Review 2026-10-26: the blocked split trains on later weeks (interpolation), the chronological run never refits (extrapolation); D26's scope ("refitted as season and strategy move") is untested. Using the protocol's own test weeks keeps every injected event identical, so blocked vs walk-forward is paired. Quasi-constant rule: a constant set-point is collinear with the intercept, the least-squares split between them is arbitrary, and a step in that set-point the next week would create a spurious prediction jump — an artefact of short windows, absent from season-wide fits | 2-week primary (follows strategy changes fastest, noisier fits); 8 weeks or expanding (closer to the blocked fit, slower to adapt); 1-day gap before each week (no reason in deployment); new injections over all scored weeks (more events, but breaks the pairing with blocked); thresholds from the last week of the window as validation (fewer fit rows; no clean validation exists in deployment); a 1-week warm-up to score the 8 January fault (very thin first model) |
| D29 | 2026-10-26 | Outcome of the walk-forward run (D28): **H7 refuted** — with weekly refit, E-0.2-exo keeps its detection profile (top group 5/6) but alarms 7.49 % at α = 1 %; only G is calibrated (one top group). The declared rule did not cover this case; **option A chosen (user, 2026-10-26): declare and run H8 — out-of-sample thresholds (D31)** before settling the headline | EXP-2026-10-26-006: E-0.2-exo 7.49 % (4.54–10.77), V-exo 1.49 % (1.12–1.87), G 1.91 % (0.94–3.15); exploratory: the training-tail threshold saturates out of sample in 4/6 compartments — the mechanism points to the threshold, not the model | B: close with a negative headline (detection carries over, calibration does not), recalibration as a perspective; C: strict reading — G as the only deployable calibrated detector (blind to the correlation breaks the project is about) |
| D30 | 2026-10-26 | **Reports:** `FULL_REPORT.md` is the single source; `REPORT.md` is generated from it by removing the blocks between `<!-- full:start -->` and `<!-- full:end -->` (theory notes with equations, appendices) and keeping the citations. Note blocks use GitHub alerts (`> [!NOTE]`; pandoc reads them with `markdown+alerts` for the HTML pages); all figures in `reports/figures/`, produced by one notebook from the caches; no "how this was built" section. Written after the walk-forward run (D28/D29) so the headline is settled | One source cannot drift; both reports share sections, figures and numbers | Two hand-maintained files (double edits, drift); collapsible `<details>` blocks (portable but not note-styled) |
| D31 | 2026-10-26 | **Out-of-sample thresholds (H8) — design declared before running.** Same weekly-refit models as D28 (trailing 4 weeks). Each week b is scored on the detector's **raw statistic** (D² for M, S-exo, V-exo, Rc; chart T² for E-0.2-exo; the analytic Gaussian score for G — the capped training-tail p-value cannot be recalibrated), divided by τ_b = the (1 − α) quantile of the out-of-sample statistics of the clean rows (unflagged) of the trailing **4 previous weeks**, each week scored by its own past-only model; at least 2 weeks required → first recalibrated week = block 6 (2020-01-26 23:00 UTC). Sensitivity: trailing 2 weeks; all previous weeks (min 2). α = 1 %. Shortlist G, M, Rc, S-exo, V-exo, E-0.2-exo (AE-C dropped: benchmark, ≈ 70 s per refit). Evaluation restricted to what is scored: protocol test weeks 9, 14, 19 (block 4 has no threshold yet) and injected events starting at or after block 6; real faults: the 4 of 28–31 January are scoreable. The blocked and D28 walk-forward results are re-reported on the **same** weeks and events (paired). **H8:** E-0.2-exo (i) is calibrated — pooled 95 % interval lower bound ≤ 1 % on test weeks 9/14/19 — and (ii) is in the top group of the 6 recalibrated detectors in ≥ 4 of 6 categories. Decision rule (complete): H8 holds → headline "deployable with weekly refit and out-of-sample thresholds", recommendation E-0.2-exo with them; H8 fails but another recalibrated detector passes (i) and (ii) → that detector is the deployment recommendation and E-0.2-exo is reported as the broadest detector with its false-alarm rate; no recalibrated detector passes both → negative headline (option B of D29) | D29 diagnostic: the 1 % level of next week's statistic lies outside the training tail; quantiles of past out-of-sample statistics are the deployable estimate of next week's tail | Recalibrate the capped p-value (impossible at saturation); conformal threshold per week with a finite-sample correction (same idea, more machinery); thresholds from the injected copies (would use labels) |
| D32 | 2026-10-26 | **Option 1 (user, 2026-10-26):** H8 supported as declared → headline "deployable with weekly refit and out-of-sample thresholds", recommendation **E-0.2-exo** with them; the two caveats are part of the headline (2.7 % over all scored weeks; threshold fragile after one bad week → 0/4 real faults), and the context regression (Rc) is named as the robust alternative. No further threshold variant is run (robust estimator → perspective, `PROJECT.md` §11.5) | EXP-2026-10-26-007: E-0.2-exo 1.73 % (0.62–3.08) on test weeks 9/14/19, top group 5/6; all scored weeks 2.69 % (1.73–3.98); real faults 0/4 (threshold inflated by one bad week; Rc and V-exo 4/4) | 2: Rc as the deployment recommendation (real-fault miss as disqualifying — a criterion not declared in D31); 3: declare H9, a robust threshold (a third post-hoc change; better tested on unseen data, D27) |

## Open questions (to be answered by EDA)

- ~~Q1 Exact variable list, units, sampling interval, time span?~~ → `data/DATA_DICTIONARY.md`
- ~~Q2 Is there a reference compartment run by growers?~~ → yes, `Reference` (Dutch commercial growers)
- ~~Q3 Which regimes matter: lamps on/off, day/night, both?~~ → both: sun × lamps (D13, EDA 05)
- ~~Q4 Autocorrelation decay time → gap buffer and resampling step?~~ → anomaly ρ < 0.1 within 2.6–4.1 h; 1-day buffer, keep 5 min (D12, EDA 04)
- ~~Q5 Per-compartment or pooled "normal" model?~~ → per compartment (D17, EDA 08)
- ~~Q6 Branches merged back into `main` when finished?~~ → yes (D5)
- ~~Q7 Heating-pipe temperatures: monitored (X) or context (C)?~~ → context: zero-coded, commanded, react to Tair (EDA 05)
- ~~Q8 AICU CO₂ ≥ 2000 ppm: sensor ceiling or deliberate dosing? Tair > 35 °C episodes: strategy or fault?~~ → ceiling (censored); strategy (EDA 02, `DATA_DICTIONARY.md` §7)
- ~~Q9 Why do 828 Reference rows have lamps on but zero computed lamp PAR?~~ → LED intensities NaN ⇒ computed PAR 0; artefact in 5 of 6 compartments (EDA 02)
- ~~Q10 Fit "normal" on the Reference compartment (human-managed) or per compartment?~~ → per compartment; Reference does not transfer (D17, EDA 08)
- ~~Q11 Reference 2020-01-08: Tair ramps smoothly to 34.3 °C in January then drops 11 °C in 5 min, next to an RH glitch — measuring-box fault (e.g. aspiration fan) or real? Not flagged by the rules.~~ → measurement fault: HumDef and the control actions contradict the logged Tair for ≈ 3.5 h; flagged by `humdef_mismatch` (D14, EDA 05)
- ~~Q12 One-sample CO₂ spikes (`co2_spike`, mostly AICU at night): dosing plume at the sensor or sampling fault?~~ → dosing plumes: all upward, 98 % during dosing; D9 "suspect" stands (EDA 05)
- ~~Q13 Start-up phase (16–30 Dec, low RH 62–77 %, young crop): exclude from fitting "normal"?~~ → yes, fit mask only (D18, EDA 08)

## Log

### 2026-10-24
- Framed the project (`PROJECT.md` v0.1): hypotheses H1–H4, evaluation by injection + calibration, 8 method branches.
- Profiled the Tikrit dataset → rejected (D2).
- Chose WUR Autonomous Greenhouse Challenge 2nd edition (D1). Variable names **not yet verified** —
  the archive could not be inspected automatically; first EDA step is the data inventory.
- Scaffolded repository; initialised Git on `main`; remote `origin` = GitHub `Sathapana/Greenhouse_Plant_Growth`.
- Archive downloaded and extracted into `data/raw/` (46 files, 99 MB).
- **EDA step 1 done** (`01_data_inventory.ipynb`, `data/DATA_DICTIONARY.md`, loader `src/greenhouse_ad/io.py` + tests):
  6 compartments × 47,809 × 5-min steps (2019-12-16 → 2020-05-30); 71-row shared logging outage;
  local time with DST shift; `*_sp` sparse → use `*_vip`; HumDef derived (r = 0.9975); no indoor light/airflow sensor;
  physically impossible values present (real faults); lamp-status/lamp-PAR inconsistency in Reference.
- Decisions D5 (merge back), D6 (X/C split — proposed), D7 (flag, don't delete).
- Findings recorded in `LABBOOK.md`: EXP-2026-10-24-001 (Tikrit dataset audit), EXP-2026-10-24-002 (EDA step 1).
- Environment set up with `uv` (deps moved from `requirements.txt` into `pyproject.toml`; `uv.lock`, `.python-version` = 3.12); tests pass.

- **EDA step 2 done** (`02_data_quality.ipynb`, `src/greenhouse_ad/clean.py` + `tests/test_clean.py`, `DATA_DICTIONARY.md` §7):
  clock is CET until the 30 March 06:30–07:45 outage and CEST after it → UTC grid of 47,797 rows (D8);
  lamp-PAR zeros = NaN-LED computation artefact (Q9); AICU 2000 ppm = sensor ceiling, Tair > 35 °C = strategy (Q8);
  sub-ambient CO₂ is crop uptake (step-1 `< 300 ppm` rule dropped); hard faults only in Reference: 6 events, 16 Dec – 31 Jan;
  no stuck climate sensors; pipe temperature 0 = circuit off. QC taxonomy (D9); D8 and D9 approved. Lab book: EXP-2026-10-24-003.

- **EDA step 3 done** (`03_univariate.ipynb`): Tair near-symmetric within regime, RH left-skewed (bounded) → logit (D11 proposed),
  CO₂ right-skewed with lamp/dosing effect; lamp regimes vanish after March; regime-conditional univariate bands are *worse*
  calibrated than global ones. **Seasonal drift dominates**: chronological split → test exceedance 2–27 % vs 1 % nominal;
  blocked split → near nominal → D10 proposed. Best candidate baseline: global Gaussian (logit RH) or quantile bands,
  Bonferroni α/3 → joint false alarms ≈ 1.3–1.4 % (median) at 1 % nominal. Start-up phase until ≈ 30 Dec (Q13). D10 and D11 approved. Lab book: EXP-2026-10-24-004.

- **EDA step 4 done** (`04_temporal.ipynb`): variance = daily profile 36–87 % + slow level 10–47 % + anomaly 3–33 %;
  anomaly memory ρ < 0.1 within 2.6–4.1 h, daily levels persist ≥ 1 week; buffer 0–3 days changes exceedance ≤ 0.5 pp
  (adjacent days slightly optimistic); 15/30-min resampling hides the Tair faults; alarm n_eff ≈ 200–1,800 → week-block CIs
  ≈ 10× i.i.d., and they include 1 % for the step-3 baseline in all compartments. D12 approved. Lab book: EXP-2026-10-24-005.

### 2026-10-25
- **Shared pipeline, first part** (`main`): `src/greenhouse_ad/features.py` (`monitored` → X = Tair, `logit_rh`, CO2air; `fit_mask`),
  `splits.py` (`blocked_split` 7-day T·T·T·V·Te with 1-day buffer, fixed origin 2019-12-15 23:00 UTC; `chronological_split` for the
  robustness run), `metrics.py` (`block_bootstrap_ci`, `rate_with_ci`: day- and week-block intervals, B = 2000, seed 0) + tests (18 pass).
  Verified on real data: shares 57.8 / 19.9 / 16.9 / 5.4 % and the EDA-04 baseline rates reproduce exactly
  (0.86 / 1.02 / 2.39 / 4.30 / 1.62 / 0.66 %); intervals differ by ≤ 0.2 pp (per-call seed, days counted from the split origin).
- **EDA step 5 done** (`05_actuator_response.ipynb`): lamps → Tair +1.5–2.1 °C within 30 min, dosing → CO₂ within one step,
  vents and pipes react to Tair in the same step (feedback), heating acts over hours. Regimes = sun × lamps (D13 proposed):
  63 / 27 / 21 % of Tair / logit RH / CO₂ variance, within-regime correlations change sign. Pipes = context (Q7) → D6 ready to confirm.
  Q11 = measurement fault (HumDef and control actions contradict the logged Tair) → new rule `humdef_mismatch` in `clean.py`
  (D14 proposed; Reference real faults 6 → 7 events, 43 → 109 rows; tests 20 pass). Q12 = dosing plumes. D6, D13 and D14 approved. Lab book: EXP-2026-10-25-001.
- **Context builder** (`features.context`, D6/D13): `sun` (Iglob > 10 W/m²), `lamps`, `regime` (sun × lamps, categorical; missing
  only on the 59 outage rows), `clock_hour` (new `clean.controller_time`, inverse of `to_utc`), 8 actuators, `Tot_PAR`/`Tot_PAR_Lamps`
  + `qc_Tot_PAR_Lamps`, 11 climate set-points, 10 weather columns (36 columns). Tests 23 pass. Checks on real data: regime η² for Tair
  reproduces EDA 05 (median 63.0 %); Reference lamps switch at 00:05 / 18:05 *clock* time on both sides of the DST switch (UTC moves
  by 1 h) — but AICU, TheAutomators and Digilog keep fixed **UTC** times, so the UTC index stays the right clock for them.
  Found: the LED-NaN artefact also zeroes the lamp part of `Tot_PAR` (`DATA_DICTIONARY.md` §4.3).
- **EDA step 6 done** (`06_multivariate.ipynb`): Σ̂ well conditioned (cond(R) ≤ 9.3); no low-dimensional structure
  (PCs 45–52 / 26–40 / 8–25 %). Regimes differ (generalised eigenvalues 0.12–2.10) but within-regime tails are heavier
  (Mardia b₂ up to 26.2) → per-regime Gaussian models alarm 1.4–3.1 % at α = 1 % (H-x refuted). The global model is near
  nominal held-out (0.42–1.23 %) **except** in block 23 (24–29 May), where four teams stopped CO₂ enrichment → D15 proposed.
  Empirical validation thresholds unstable at 0.1 %; χ²₃ does as well. Lab book: EXP-2026-10-25-002.
- **D15 decided: keep** block 23 in validation (option a); `splits.WIND_DOWN_BLOCK` / `wind_down_mask` added for the
  with/without sensitivity check (tests 24 pass). Notebook 06 corrected: training ends 23 May (24 May is buffer).
- **EDA step 7 done** (`07_physics_features.ipynb`, new `src/greenhouse_ad/physics.py`: VPD, dew point, absolute humidity,
  humidity deficit, `humid_runs`; `clean.py` imports `humidity_deficit` from it; tests 27 pass). Physics features are
  deterministic in (Tair, Rhair) → X unchanged. Literature checked first-hand: RH > 90 % is sourced (Baptista et al. 2011/2012,
  NC State); duration classes and VPD limits are not → D16 proposed (RH > 90 % ≥ 4 h, sensitivity 1–6 h). RH > 90 % in 12–30 % of
  rows, mostly at night: humid nights are normal operation, so H4 can only show whether detectors flag *unusual* humid
  episodes. D16 approved (constants + `risk_windows` in `physics.py`, tests 28 pass). Lab book: EXP-2026-10-25-003.
- **EDA step 8 done — EDA phase complete** (`08_compartments.ipynb`): "normal" is strategy-specific — a model borrowed from
  another compartment alarms 0.07–28 % (own 0.42–1.23 %); Reference does not transfer (Q10). Pooled models look calibrated only
  by being wider (faults 1.15–1.67× larger needed) → D17 proposed (per-compartment models). Start-up weeks atypical, training-only,
  widen Σ̂ up to 1.85× → D18 proposed (exclude from fitting). Lab book: EXP-2026-10-25-004.
- **D17, D18 approved.** D18 implemented in `features.fit_mask` (`START_UP_END`; tests 28 pass). Notebooks 05–08 were run with
  the pre-D18 mask; `fit_mask(d, exclude_start_up=False)` reproduces their numbers.
- **Shared pipeline completed** (pending D19): `detectors/base.py` (`Detector` protocol, runtime-checkable), detection metrics in
  `metrics.py` (`alarm_runs`, `false_alarms_per_day`, `event_detection` with 1-h tolerance, `pr_auc`, `attribution`), `injection.py`
  (I1–I5, seeded, ground-truth table); tests 36 pass. **Injection check** (`notebooks/00_protocol/01_injection_check.ipynb`):
  I1/I4 discriminate; I3/I5 invisible to single-step context-free reference detectors (as intended); I2 redesigned (minimum break
  size instead of duration — the first version was invisible to any method); `event_detection` time-zone bug fixed.
  D19 proposed. Lab book: EXP-2026-10-25-005.
- **D19 approved; protocol frozen.** `METHODOLOGY.md` v1.0 (§2.3 parameters, §2.4 detection rules); tag `protocol-v1`.
- **Method branches created** from `protocol-v1` (all eight, local). **Evaluation harness** on `main`: `greenhouse_ad.evaluate`
  (`load`, `evaluate`, `evaluate_all`) runs §2 unchanged — calibration (val, val w/o wind-down, test; α = 1 %, 0.1 %),
  real-fault events, all D19 injected copies with null control; optional `calibrate(X_val, C_val)` hook for empirical
  thresholds. Shared code, not a protocol change → no tag bump; merged into each branch. Tests 37 pass.
  Conventions: lab-book entries for method work are written on `main` (like PROGRESS); a branch may add
  `tests/test_detector_<method>.py` besides the three files of rule 3.
- **Method 01 evaluated** (branch commit `c753b2c`): univariate bands, 4 variants; primary G calibrated (test 0.45–0.88 %, all
  week-block CIs contain 1 %), real faults 6/7, in-band I2 detected at the null rate → H1 premise holds; regime bands ≈ 3× over
  nominal but raise I5 PR-AUC 0.04–0.07 → 0.24–0.37. Lab book: EXP-2026-10-25-006.
- **Method 01 merged** into `main` (PR #1, merge commit `5c8ad21`; branch kept). `main` merged into `method/02-mahalanobis`.
- **Method 02 evaluated and merged** (branch commit `84e3186`; PR #2, merge commit `5f38ed7`): global Mahalanobis D², F threshold,
  RBC contributions. Calibrated but conservative (test 0.29–1.07 %, mean 0.51 %; test D² below χ²₃ in all compartments); in-band
  I2 recall 0.19 vs univariate 0.08 (paired +0.11, 95 % CI 0.08–0.15) → H1 supported, small effect; H2 not supported under the
  blocked split; validation thresholds inflated up to 2.5× by the wind-down block. Lab book: EXP-2026-10-25-007.
- **Method 03 evaluated and merged** (branch commit `d687725`; PR #3, merge commit `412c82e`): reweighted MCD (h = 0.75 n primary,
  maximal-breakdown variant), D² and RBC as method 02. Negative result: the MCD drops 10–16 % of training rows — 21–56 % of day
  rows, midday hours, spring blocks — so "normal" is a mixture, not a contaminated ellipse. R75 test 2.5× nominal (R50 9×); paired
  in-band I2 excess over M +0.03 (CI −0.01–0.07); PR-AUC ≈ M. Classical M stays the reference global model. Lab book: EXP-2026-10-25-008.
- **Automatoes week checked** (`notebooks/00_protocol/02_automatoes_co2_week.ipynb`): the 51 % MCD rejection in training block 5
  is a CO₂-enrichment trial — `co2_sp` 700 → 1000 ppm from 2020-01-21 12:30 to 01-27 14:05 UTC, CO₂ tracks the set-point, no QC
  flag, no other compartment affected. Not a fault; D20 approved (keep in training, no protocol change). `DATA_DICTIONARY.md` §7 updated.
  Lab book: EXP-2026-10-25-009.
- **Method 04 evaluated and merged** (branch commit `667824a`; PR #4, merge commit `495d7c0`): PCA-MSPC, T² (F limit) + SPE (Box),
  Bonferroni over the two, RBC of the dominating statistic; k by element-wise PRESS = 1 in all compartments. Calibrated (test mean
  0.51 %); P\* below M on I1/I2/I4 (in-band I2 excess −0.07, CI −0.10 – −0.04), P2 ≈ M. H3 not supported: I2 no more SPE-dominated
  than I1/I4, attribution 0.75 vs 0.86 (M), SPE contributions tie at k = p − 1. Lab book: EXP-2026-10-25-010.
- **Structure check** (`notebooks/00_protocol/03_structure_narrowing.ipynb`): linear conditioning of X on nested context sets.
  Regime + diurnal + instantaneous weather removes the day/night concentration of the MCD rejections, set-points the spring one;
  new season features (day length, trailing 24-h radiation / outdoor temperature) add nothing. Conditioned residuals are
  heavy-tailed (χ²₃ 2.4–3.7 % at 1 % on test; training quantile → 0.7–1.1 %). Lab book: EXP-2026-10-25-011.
- **D21 approved:** `features.diurnal(index)` (UTC-hour sin/cos, harmonics 1–2) + test (61 pass); `METHODOLOGY.md` §2.1 note.
  Shared code, not a protocol change → no tag bump; `main` merged into `method/05` … `method/08`.
- **Method 05 evaluated and merged** (branch commit `546bac4`; PR #5, merge commit `50400ea`): per-regime Gaussians (Ra, primary;
  Ra-F), context regression Rc, GMM by BIC; −log10 tail scores, RBC. Ra catches I5 (excess 0.40) but alarms 1.91 % at 1 %;
  Rc calibrated (0.84 %), 7/7 real faults, I5 0.20, in-band I2 +0.09 vs M (CI 0.04–0.14), attribution 0.90. GMM 19–24 components,
  2.5 %. H2 (regime-only conditioning restores calibration) refuted; regime + diurnal + weather with an empirical tail is
  calibrated. Lab book: EXP-2026-10-25-012.
- **Shared fix — log-tail underflow** (`main`): `scipy.stats.chi2.logsf` / `f.logsf` return −inf once the tail underflows
  (χ²₃ beyond ≈ 1400), found in branch 06 where innovations reach D² ≈ 10⁴. New `greenhouse_ad.tails` (`chi2_logsf`, `f_logsf`,
  via `scipy.stats.make_distribution` log-space `logccdf`) + tests; `pca_mspc.py` and `regime_conditional.py` switched to it.
  Check on all six compartments (clean series and the I1 6σ copy): no −inf ever occurred for P\*, P2, Ra-F; scores identical to
  ≤ 4·10⁻¹⁶, no alarm changed → methods 04/05 results stand. Shared code, not a protocol change → no tag bump. Tests 71 pass.
- **D22 approved (option a):** supplementary interior check in the harness (`metrics.interior_detection`, `INTERIOR_EDGE` 15 min;
  `evaluate` events/summary columns) + tests (72 pass); `METHODOLOGY.md` §2.4 note. Verified on Reference with M: recall and null
  unchanged, interior NaN for I1. Shared code, not a protocol change → no tag bump.
- **Method 06 evaluated and merged** (branch commit `c1788e5`; PR #6, merge commit `fc8781f`): VARX(6) (primary), V-χ², Kalman
  local level, static S with set-points. V calibrated (0.92 %), wind-down-robust, 2.3 notifications/day; V-χ² 4.6 %. Boundary check:
  V/K detect injection edges (interior excess ≈ 0), S/Rc the anomalous state → D22. S: best PR-AUC so far; vs Rc in-band I2 +0.12,
  I5 +0.25. Lab book: EXP-2026-10-25-013.
- **Method 07 evaluated and merged** (branch commit `5f0be74`; PR #7, merge commit `9811202`): MEWMA on S (λ = 0.05 primary, 0.2,
  0.01, validation tail), MCUSUM on S and on VARX innovations. Σ_Z estimated (textbook off by 10³–10⁵). E: interior I3 0.24 / I4 0.70,
  paired vs S +0.09 / +0.32; ARL₀ ≈ 7 days; test 1.31 %, validation 4.4 % with wind-down; real faults 4/7. E-0.2: 1.07 %, 7/7, best
  PR-AUC on I2/I3/I5. MCUSUM on S unusable (38–73 %). Lab book: EXP-2026-10-25-014.
- **Method 08 evaluated and merged** (branch commit `bbb9ac8`; PR #8, merge commit `d3a1473`): Isolation Forest (primary, X +
  context), IF on X, LOF, dense autoencoder; validation-tail thresholds (conservative on test, 0.39–0.77 %). IF-C 0/7 real faults,
  interior excess ≈ 0, PR-AUC 0.20; AE-C 7/7, PR-AUC 0.51, beats S only on I4 (+0.08, CI 0.02–0.16). §4.8 answer: the white-box
  methods are better. All eight branches merged. Lab book: EXP-2026-10-25-015.
- **Final comparison** (`main`, `notebooks/09_final-comparison/01_comparison.ipynb`, `reports/final-comparison/RESULTS.md`):
  15 detectors (branch primaries, best variants, 3 Bonferroni combinations via new `detectors/combined.py` + tests, 103 pass),
  pooled calibration with cluster bootstrap, per-type (interior) excess with event bootstrap, H4. All branch numbers reproduced.
  Only Ra and R75 miscalibrated; E-0.2 top group in 5/6 categories; combinations do not dominate; H4 not supported (ratio ≤ 1.30,
  no interval above 1). Verdicts: H1 supported, H2 mostly refuted, H3 split refuted / attribution supported, H4 not supported.
  D23 approved (E-0.2 recommended; K-SE alternative). Lab book: EXP-2026-10-25-016.
- **D23 approved** (E-0.2 recommended; K-SE alternative). **`PROJECT.md` v0.3**: hypothesis table gains a verdict column (H1
  supported; H2 mostly refuted, reframed; H3 split refuted / attribution supported; H4 not supported), methods table gains an
  outcome column, superseded facts updated (X and pipes, UTC, real faults, risk window, blocked split, interior check), new §11
  Outcome (hypotheses with evidence, recommended detector, lessons, limits).

### 2026-10-26
- **Project review** (portfolio preparation): fixes for set-point leakage, robustness runs and test-set selection added as
  next actions 16–19.
- **Data provenance corrected:** `data/raw/` comes from the Kaggle mirror (`piantic`), not from the 4TU `.7z`; the MD5 was
  never verified (`METHODOLOGY.md` §5 said it was). `PROJECT.md` §4.1, `METHODOLOGY.md` §3/§5, `CLAUDE.md`, `DATA_DICTIONARY.md`
  corrected; `py7zr` removed from the dev dependencies. Lab book: EXP-2026-10-26-001.
- **Next action 15 (literature)**: Prenger & Ling read first-hand (OSU AEX-804-01, mirror copy): VPD < 0.20 kPa infection,
  < 0.43 kPa fungal survival; Baptista et al. duration classes still paywalled. VPD < 0.2 kPa ≥ 4 h windows are a stricter subset
  of D16 (Jaccard 0.26–0.81); H4 with them: no interval above 1. **D24 approved** — `physics.RISK_VPD`, `vpd_risk_windows` + test;
  `METHODOLOGY.md` §3.1, `PROJECT.md` §5/§11.4 updated. Lab book: EXP-2026-10-26-002.
- **Shared code for 17b**: `setpoints=` of `StaticResidual` / `VARX` / `KalmanLevel` / `MEWMA` / `MCUSUM` also takes a column
  tuple (`residual_based.exog`) + test (detector setting, no protocol change).
- **Next action 17a/17b (set-point leakage)**: `notebooks/00_protocol/04_setpoint_leakage.ipynb`. Response test on training rows:
  feedback only Automatoes `window_pos_lee_vip` (partial R² 0.042) and Digilog `co2_vip` (0.018); vent / humidity / pipe set-points
  exogenous everywhere (prior refuted); real faults: actuators react, set-points follow their schedule. Ablation: E-0.2-exo stays in
  the top group (5/6), 1.08 %, 7/7; leakage ≈ +0.02 on I2. **D25 approved.** Lab book: EXP-2026-10-26-003.
- **Next action 18 (robustness runs)**: harness gains `load(split="chronological")` and `evaluate(fitted=…)`, `features.exogenous_setpoints`
  (D25 constant); tests 108 pass. `notebooks/10_robustness/`: chronological split — all miscalibrated (E-0.2-exo 40.6 %, V-exo
  7.3 % at α = 1 %), H5 refuted for the state models; transfer — context models 11–37 % off-diagonal vs G/M 1.6–2.5 %, H6 partly.
  Report `reports/robustness/RESULTS.md`. **D26 approved** (scope note on the recommendation). Lab book: EXP-2026-10-26-004.
- **Next action 19 (selection on test data)**: a — stated in D23, final-comparison report, `PROJECT.md` §11.2; b — rule R written
  down and bootstrapped (paired clusters, events, real faults; B = 2000): E-0.2 selected in 98.2 %, E-0.2-exo in 98.0 % — stable;
  c — confirmatory test kept as a perspective (user decision, **D27**). Lab book: EXP-2026-10-26-005.
- **`PROJECT.md` v0.4** — closes next actions 16–19: hypothesis table gains H5 (refuted for the state models) and H6 (partly
  supported); §11.2 recommends E-0.2-exo with how it was chosen (selected on test, stable 98 %) and its scope (D26); §11.3 lessons
  5–6; §11.4 limits; new §11.5 perspectives (confirmatory test D27, refitting schedule, literature).
- **Walk-forward evaluation declared (D28)** before any run: weekly refit on the trailing 4 weeks (2 / 8 / expanding reported),
  protocol test weeks and injections (paired), quasi-constant set-points dropped per window, H7 and its decision rule; 4 of 7 real
  faults scoreable. **D30** — report format (single source `FULL_REPORT.md` → `REPORT.md`). Lab book: EXP-2026-10-26-006 (open).
- **Walk-forward run** (EXP-2026-10-26-006; executed in a cloud workspace, results copied back): **H7 refuted** — E-0.2-exo
  7.49 % (4.54–10.77) at α = 1 % on the test weeks, detection profile kept (top group 5/6); only G calibrated (1.91 %);
  V-exo 1.49 %; exploratory: the training-tail threshold saturates out of sample in 4/6 compartments. `src/greenhouse_ad/walkforward.py`
  + tests (112 pass), `notebooks/10_robustness/03_walk_forward.ipynb`, `reports/robustness/RESULTS.md` §(c). D29 proposed.
- **D29** (walk-forward outcome): option A chosen — **H8 / D31 declared before running**: weekly-refit models scored on their raw
  statistic with a threshold from the trailing 4 weeks of out-of-sample statistics (min 2; first recalibrated week 26 January);
  test weeks 9/14/19 and events from block 6 on, paired with blocked and D28. Lab book: EXP-2026-10-26-007 (open).
- **H8 run** (EXP-2026-10-26-007; cloud workspace, results copied back): out-of-sample thresholds bring the weekly-refit models
  to near nominal on the test weeks (E-0.2-exo 6.18 → 1.73 %), top group 5/6 → **H8 supported as declared**; caveats: 2.69 % over all
  scored weeks, E-0.2-exo / S-exo 0/4 real faults (threshold inflated after one bad week; Rc, V-exo 4/4). `OutOfSampleThreshold`
  + test (113 pass), `notebooks/10_robustness/04_oos_thresholds.ipynb`, `reports/robustness/RESULTS.md` §(d). D32 proposed.
- **D32 approved (option 1)** — headline: deployable with weekly refit and out-of-sample thresholds (E-0.2-exo 1.7 % on test weeks,
  5/6 top groups), caveats in the headline (2.7 % over the season; fragile threshold → 0/4 real faults), Rc as the robust alternative.
  **`PROJECT.md` v0.5**: H7 (refuted), H8 (supported as declared), §11.2 rewritten, lesson 7, limits, perspectives (robust threshold;
  confirmatory test with the deployment setting); §6 "five pillars", §8, §9 updated. `CLAUDE.md`: blocked split described correctly.
- **Reports (D30):** 15 figures (`notebooks/11_report-figures/01_figures.ipynb`, from the caches; reference palette, white
  background); `FULL_REPORT.md` — abstract, 9 sections, theory notes, appendices A–G, references checked against the lab book and
  the 4TU record (dataset authors Hemming et al. 2020); `REPORT.md` generated from it (`scripts/build_report.py`, test added).

