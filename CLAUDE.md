# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A research project, not an application: multivariate anomaly detection (Mahalanobis → robust / PCA-MSPC /
regime-conditional / residual-based / MEWMA / black-box benchmarks) on the WUR Autonomous Greenhouse Challenge,
2nd edition (2019) data. White-box is a hard requirement: every detector must explain its alarms per variable.

Read these before substantive work — they are the source of truth and are kept current:
- `PROJECT.md` — framing, hypotheses H1–H4, dataset facts, known gaps.
- `METHODOLOGY.md` — branch workflow, frozen contracts (detector interface, splits, injection taxonomy, metrics), EDA plan, per-method specs.
- `PROGRESS.md` — status board, EDA checklist, next actions, **decision log (D1…)** and open questions (Q1…).
- `LABBOOK.md` — append-only experiment log.
- `data/DATA_DICTIONARY.md` — every column, unit and proposed role (X monitored / C context / chk).

## Environment (uv)

```bash
uv sync                                   # create .venv from uv.lock (Python 3.12 via .python-version)
uv run pytest                             # all tests
uv run pytest tests/test_io.py::test_excel_epoch   # single test
uv run jupyter lab                        # notebooks
uv add <pkg>        /  uv add --dev <pkg> # runtime vs dev-group dependency (updates uv.lock — commit it)
```

Runtime deps are in `[project.dependencies]`; notebook/plotting/test tooling is in the `dev` group.
No linter or formatter is configured.

## Data

- `data/raw/` holds the raw dataset — Kaggle mirror of the WUR 4TU record, see `PROJECT.md` §4.1 (one folder per compartment + `Weather/`), git-ignored and **read-only** —
  never modify it. `data/interim/` and `data/processed/` are regenerated outputs (parquet). Everything under `data/`
  is ignored except `.gitkeep` files and `DATA_DICTIONARY.md`.
- `greenhouse_ad.io` reads raw files (Excel serial dates rounded to the 5-min grid; **naive local labels**).
  For analysis use `greenhouse_ad.clean` (`clean_climate`, `clean_weather`): converts to a regular **UTC** grid
  (the logger switches CET→CEST inside the 2020-03-30 06:30–07:45 outage, not at the legal time) and adds
  `qc_<var>` flags with reasons from `qc_reasons`. Rule definitions and counts: `data/DATA_DICTIONARY.md` §7.
- Compartments: `Reference` (human growers) + 5 AI teams; see `io.COMPARTMENTS`.

## Architecture & workflow rules

- `src/greenhouse_ad/` is the shared pipeline: `io.py`, `clean.py`, `features.py` (X = Tair, `logit_rh`, CO2air; `fit_mask`; `context` = regime, clock, actuators, set-points, weather),
  `splits.py` (`blocked_split`, `chronological_split`, `wind_down_mask` for the D15 sensitivity check), `metrics.py` (block-bootstrap rate intervals; alarm runs, event detection, PR-AUC, attribution), `physics.py` (VPD, dew point,
  humidity deficit, D16 `risk_windows`), `injection.py` (I1–I5 into test rows, seeded, ground-truth table),
  `tails.py` (χ² / F log tail probabilities without underflow, for −log10 p scores).
  `evaluate.py` runs the frozen protocol for any detector (`evaluate(make_detector, load(compartment))`).
  `src/greenhouse_ad/detectors/base.py` holds the `Detector` protocol; each method branch adds one module there;
  `detectors/combined.py` (Bonferroni max of −log10 p detectors) was added on `main` for the final comparison
  (`notebooks/09_final-comparison/`, `reports/final-comparison/`).
  Protocol checks (not EDA, not method results) live in `notebooks/00_protocol/`. Robustness runs (§2.2, outside the main
  protocol: `evaluate.load(split="chronological")`, `evaluate(..., fitted=det)` for fit-on-A / evaluate-on-B) live in
  `notebooks/10_robustness/` (`reports/robustness/`). Set-point context: use `features.exogenous_setpoints(compartment)` (D25).
- Every detector implements the `Detector` protocol in `METHODOLOGY.md` §2.1: `fit`, `score` (higher = more
  anomalous, same index as X), `threshold(alpha)`, and a mandatory `explain` (per-variable contributions).
  `X` = monitored climate variables, `context` = conditioning variables.
- Git workflow (`METHODOLOGY.md` §1):
  - `PROJECT.md`, `METHODOLOGY.md`, `PROGRESS.md` are edited on `main` only.
  - EDA and shared code are built on `main` before tag `protocol-v1`; method branches `method/NN-<name>` are created
    from that tag and only add `detectors/<method>.py`, `notebooks/<NN>_<method>/`, `reports/<method>/RESULTS.md`.
  - Shared-code changes go to `main` first, then get merged into open branches; protocol changes bump the tag.
- **Flag, don't delete**: cleaning adds per-variable `qc_flag` columns; detectors fit on unflagged rows, but flagged
  rows stay in evaluation sets (they are the real-fault test set).
- Splits are blocked per compartment (7-day blocks, train·train·train·val·test) with a 1-day gap buffer (D10, D12); anomaly injection only into test data with
  fixed seeds; all randomness seeded.
- EDA notebooks live in `notebooks/00_eda/NN_<topic>.ipynb`; each EDA step ends with a conclusion in `PROGRESS.md`
  and an entry in `LABBOOK.md`.

## Documentation conventions

- `LABBOOK.md`: entries `EXP-YYYY-MM-DD-NNN`, appended at the bottom and added to the index; never rewrite a closed
  entry — add a new one referencing it. Sections: metadata block, Objective (with falsifiable hypothesis),
  Operations (code actually run), Results, Status & Summary. Negative results are findings.
- Record decisions in the `PROGRESS.md` decision log with rationale and alternatives; strike through answered
  open questions with a pointer to where they were answered.
- Reports: edit `FULL_REPORT.md` only — full-only text between `<!-- full:start -->` / `<!-- full:end -->`, short-report-only text
  as `<!-- report: … -->`; then run `python scripts/build_report.py` (never edit `REPORT.md`; `--check` fails if it is stale).
  Figures come from `notebooks/11_report-figures/01_figures.ipynb` into `reports/figures/`.
- Do not invent domain thresholds (e.g. disease-risk VPD limits) — they must be sourced from literature and are
  marked TODO until then.
