# Progress

> Lives on `main` only. Framing: [`PROJECT.md`](PROJECT.md) · How: [`METHODOLOGY.md`](METHODOLOGY.md)

## Status board

| Phase / branch | Status | Protocol | Result summary |
|----------------|--------|----------|----------------|
| Framing (`PROJECT.md`) | ✅ v0.1 | — | Revise after EDA step 1 |
| Phase 0 — EDA (`main`) | ⏳ not started | — | — |
| Shared pipeline + `protocol-v1` (`main`) | ⏳ not started | — | — |
| `method/01-univariate-baseline` | ⬜ not created | — | — |
| `method/02-mahalanobis` | ⬜ not created | — | — |
| `method/03-robust-mcd` | ⬜ not created | — | — |
| `method/04-pca-mspc` | ⬜ not created | — | — |
| `method/05-regime-conditional` | ⬜ not created | — | — |
| `method/06-residual-based` | ⬜ not created | — | — |
| `method/07-mewma` | ⬜ not created | — | — |
| `method/08-benchmarks` | ⬜ not created | — | — |

### EDA checklist (`METHODOLOGY.md` §3)

- [ ] 1 Data inventory → `data/DATA_DICTIONARY.md` (**gate**: revise `PROJECT.md` §4)
- [ ] 2 Data quality → cleaning rules
- [ ] 3 Univariate distributions
- [ ] 4 Temporal structure → gap-buffer length, resampling step
- [ ] 5 Actuator response → regime definition
- [ ] 6 Multivariate structure → Mahalanobis assumption diagnostics
- [ ] 7 Physics features (VPD, dew point) → risk-window definition (literature-sourced)
- [ ] 8 Compartment comparison → per-compartment vs pooled

## Next actions

1. Download `AutonomousGreenhouseChallenge_edition2.7z` from <https://data.4tu.nl/articles/_/12764777/2>
   and save it to `data/raw/`. Verify MD5 = `2a0c7f3332881caef54ca8f4dc60c9a3`.
2. Create the Python environment from `requirements.txt`.
3. Start EDA step 1 (data inventory).

## Decision log

| ID | Date | Decision | Rationale | Alternatives considered |
|----|------|----------|-----------|-------------------------|
| D1 | 2026-10-24 | Primary data = Autonomous Greenhouse Challenge, 2nd edition (WUR, 2019) | Real coupled climate + actuator data, 6 compartments, CC0, small | 3rd edition (lettuce, 2022); physics-based simulator |
| D2 | 2026-10-24 | Tikrit "Advanced IoT Agriculture" dataset not used | No climate variables or timestamps; 30,000 rows = 18 base points + Gaussian jitter (n_eff = 18, p = 12) | Use as toy for Mahalanobis mechanics |
| D3 | 2026-10-24 | Workflow: docs + EDA + shared pipeline on `main`; one branch per method, created from tag `protocol-v1` | Identical evaluation protocol across methods; docs conflict-free | Branches from the start |
| D4 | 2026-10-24 | Outdoor weather = conditioning context, not monitored variable | Glasshouse is ventilated, not closed | Monitor all variables jointly |

## Open questions (to be answered by EDA)

- Q1 Exact variable list, units, sampling interval, time span? (step 1)
- Q2 Is there a reference compartment run by growers, distinct from the AI teams? (step 1)
- Q3 Which regimes matter: lamps on/off, day/night, both? (step 5)
- Q4 Autocorrelation decay time → gap buffer and resampling step? (step 4)
- Q5 Per-compartment or pooled "normal" model? (step 8)
- Q6 Branches merged back into `main` when finished? (proposed: yes — `METHODOLOGY.md` §1 rule 5)

## Log

### 2026-10-24
- Framed the project (`PROJECT.md` v0.1): hypotheses H1–H4, evaluation by injection + calibration, 8 method branches.
- Profiled the Tikrit dataset → rejected (D2).
- Chose WUR Autonomous Greenhouse Challenge 2nd edition (D1). Variable names **not yet verified** —
  the archive could not be inspected automatically; first EDA step is the data inventory.
- Scaffolded repository; initialised Git on `main`.
