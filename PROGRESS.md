# Progress

> Lives on `main` only. Framing: [`PROJECT.md`](PROJECT.md) · How: [`METHODOLOGY.md`](METHODOLOGY.md) · Experiments: [`LABBOOK.md`](LABBOOK.md)

## Status board

| Phase / branch | Status | Protocol | Result summary |
|----------------|--------|----------|----------------|
| Framing (`PROJECT.md`) | ✅ v0.2 | — | Revised after EDA step 1 |
| Phase 0 — EDA (`main`) | 🔄 in progress (1/8) | — | Step 1 done: `data/DATA_DICTIONARY.md` |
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

- [x] 1 Data inventory → `data/DATA_DICTIONARY.md` (**gate**: revise `PROJECT.md` §4) — 2026-10-24
- [ ] 2 Data quality → cleaning rules
- [ ] 3 Univariate distributions
- [ ] 4 Temporal structure → gap-buffer length, resampling step
- [ ] 5 Actuator response → regime definition
- [ ] 6 Multivariate structure → Mahalanobis assumption diagnostics
- [ ] 7 Physics features (VPD, dew point) → risk-window definition (literature-sourced)
- [ ] 8 Compartment comparison → per-compartment vs pooled

## Next actions

1. ~~Create the Python environment~~ → done with `uv sync` (Python 3.12, `uv.lock`); `uv run pytest` passes.
2. Run `notebooks/00_eda/01_data_inventory.ipynb` to reproduce the step-1 tables.
3. Confirm or amend D6 (monitored vs context variables).
4. EDA step 2 — data quality (daylight-saving correction first).

## Decision log

| ID | Date | Decision | Rationale | Alternatives considered |
|----|------|----------|-----------|-------------------------|
| D1 | 2026-10-24 | Primary data = Autonomous Greenhouse Challenge, 2nd edition (WUR, 2019) | Real coupled climate + actuator data, 6 compartments, CC0, small | 3rd edition (lettuce, 2022); physics-based simulator |
| D2 | 2026-10-24 | Tikrit "Advanced IoT Agriculture" dataset not used | No climate variables or timestamps; 30,000 rows = 18 base points + Gaussian jitter (n_eff = 18, p = 12) | Use as toy for Mahalanobis mechanics |
| D3 | 2026-10-24 | Workflow: docs + EDA + shared pipeline on `main`; one branch per method, created from tag `protocol-v1` | Identical evaluation protocol across methods; docs conflict-free | Branches from the start |
| D4 | 2026-10-24 | Outdoor weather = conditioning context, not monitored variable | Glasshouse is ventilated, not closed | Monitor all variables jointly |
| D5 | 2026-10-24 | Finished method branches are merged back into `main` | Single final benchmark run on `main` with all detectors | Keep branches separate, compare reports |
| D6 | 2026-10-24 | *Proposed:* monitored X = {Tair, Rhair, CO2air} (+ PipeLow/PipeGrow pending step 5); actuators, computed light, `*_vip`, weather = context C; `HumDef` = cross-check only | No indoor light/airflow sensor; HumDef ≈ f(Tair, Rhair); actuators are bounded/discrete (non-Gaussian) | Put actuators and Tot_PAR into X too (simpler, but mixes controls with states) |
| D7 | 2026-10-24 | Cleaning flags faulty values instead of deleting them | They are real anomalies → real-fault test set | Drop them |

## Open questions (to be answered by EDA)

- ~~Q1 Exact variable list, units, sampling interval, time span?~~ → `data/DATA_DICTIONARY.md`
- ~~Q2 Is there a reference compartment run by growers?~~ → yes, `Reference` (Dutch commercial growers)
- Q3 Which regimes matter: lamps on/off, day/night, both? (step 5)
- Q4 Autocorrelation decay time → gap buffer and resampling step? (step 4)
- Q5 Per-compartment or pooled "normal" model? (step 8)
- ~~Q6 Branches merged back into `main` when finished?~~ → yes (D5)
- Q7 Heating-pipe temperatures: monitored (X) or context (C)? (step 5)
- Q8 AICU CO₂ ≥ 2000 ppm: sensor ceiling or deliberate dosing? Tair > 35 °C episodes: strategy or fault? (step 2)
- Q9 Why do 828 Reference rows have lamps on but zero computed lamp PAR? (step 2)
- Q10 Fit "normal" on the Reference compartment (human-managed) or per compartment? (step 8)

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
