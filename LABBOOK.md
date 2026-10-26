# Lab book — Multivariate anomaly detection for greenhouse micro-climates

> Chronological record of experiments: what was done, what was found, what failed.
> Framing: [`PROJECT.md`](PROJECT.md) · How: [`METHODOLOGY.md`](METHODOLOGY.md) · Status: [`PROGRESS.md`](PROGRESS.md)

**Conventions**
- One entry per experiment, ID `EXP-YYYY-MM-DD-NNN`, appended at the bottom; never rewrite a closed entry — add a new one that references it.
- Each entry: metadata block, **Objective** (goal + falsifiable hypothesis), **Operations** (code actually run), **Results**, **Status & Summary**; optional sections only when they add information.
- Negative results are findings, not disclaimers.

## Index

| ID | Date | Title | Status | Outcome |
|----|------|-------|--------|---------|
| [EXP-2026-10-24-001](#exp-2026-10-24-001) | 2026-10-24 | Suitability of the Tikrit "Advanced IoT Agriculture" dataset | completed | Hypothesis refuted → dataset rejected (D2) |
| [EXP-2026-10-24-002](#exp-2026-10-24-002) | 2026-10-24 | EDA step 1 — inventory of the WUR Autonomous Greenhouse Challenge (2nd ed.) | completed | Data usable; 2 of 4 hypotheses refuted → framing revised (D6, D7) |
| [EXP-2026-10-24-003](#exp-2026-10-24-003) | 2026-10-24 | EDA step 2 — data quality and cleaning rules | completed | Clock switch located; 3 of 5 step-1 rules flag real behaviour, not faults → `clean.py` (D8, D9) |
| [EXP-2026-10-24-004](#exp-2026-10-24-004) | 2026-10-24 | EDA step 3 — univariate distributions and band calibration | completed | Seasonal drift breaks chronological-split calibration → blocked split proposed (D10); logit RH (D11) |
| [EXP-2026-10-24-005](#exp-2026-10-24-005) | 2026-10-24 | EDA step 4 — temporal structure, buffer and resampling | completed | Anomaly memory ≈ 3–4 h; 1-day buffer, keep 5 min; rate metrics need block-bootstrap CIs (D12) |
| [EXP-2026-10-25-001](#exp-2026-10-25-001) | 2026-10-25 | EDA step 5 — actuator response, regimes, pipe role, open fault questions | completed | Regimes = sun × lamps (D13); pipes = context (D6); 2020-01-08 ramp = measurement fault → `humdef_mismatch` rule (D14); CO₂ spikes = dosing plumes |
| [EXP-2026-10-25-002](#exp-2026-10-25-002) | 2026-10-25 | EDA step 6 — multivariate structure and Mahalanobis assumptions | completed | Regime models worsen Gaussian calibration; global model near nominal except an end-of-season CO₂ wind-down week (D15) |
| [EXP-2026-10-25-003](#exp-2026-10-25-003) | 2026-10-25 | EDA step 7 — physics features and disease-risk windows | completed | Physics features redundant with X; RH > 90 % sourced, duration not → risk window RH > 90 % ≥ 4 h proposed (D16) |
| [EXP-2026-10-25-004](#exp-2026-10-25-004) | 2026-10-25 | EDA step 8 — compartment comparison, pooling, start-up phase | completed | Normal is strategy-specific; pooled models trade sensitivity for apparent calibration → per-compartment (D17); start-up out of fitting (D18) |
| [EXP-2026-10-25-005](#exp-2026-10-25-005) | 2026-10-25 | Protocol check — anomaly injection on the real test data | completed | I1/I4 discriminate; I3/I5 need dynamic/contextual methods; I2 redesigned (break size as magnitude); D19 proposed |
| [EXP-2026-10-25-006](#exp-2026-10-25-006) | 2026-10-25 | Method 01 — univariate bands (baseline for H1) | completed | Primary G calibrated (test 0.45–0.88 % at 1 %); in-band I2 at chance (H1 premise); regime bands ≈ 3× over nominal |
| [EXP-2026-10-25-007](#exp-2026-10-25-007) | 2026-10-25 | Method 02 — global Mahalanobis distance (multivariate contrast for H1) | completed | Calibrated, conservative (test 0.29–1.07 % at 1 %); in-band I2 0.19 vs univariate 0.08 (H1, small effect); H2 not supported |
| [EXP-2026-10-25-008](#exp-2026-10-25-008) | 2026-10-25 | Method 03 — robust Mahalanobis distance (MCD) | completed | Negative: MCD rejects sunny spring days (normal is a mixture, not contaminated); R75 2.5× nominal; no excess-recall gain over M |
| [EXP-2026-10-25-009](#exp-2026-10-25-009) | 2026-10-25 | Training-data check — Automatoes week rejected by the MCD | completed | Not a fault: CO₂ set-point trial at 1000 ppm (01-21 → 01-27); kept in training (D20) |
| [EXP-2026-10-25-010](#exp-2026-10-25-010) | 2026-10-25 | Method 04 — PCA-MSPC (T² and SPE; test of H3) | completed | H3 not supported: SPE does not isolate breaks, attribution 0.75 vs 0.86 (M); PRESS-k = 1 detects less than M; k = 2 ≈ M |
| [EXP-2026-10-25-011](#exp-2026-10-25-011) | 2026-10-25 | Structure check — which context narrows the day/season structure? | completed | Existing context (regime, diurnal, weather, set-points) removes it; new season features add nothing; conditioned residuals heavy-tailed (χ² 2.4–3.7 % at 1 %) → `features.diurnal` (D21) |
| [EXP-2026-10-25-012](#exp-2026-10-25-012) | 2026-10-25 | Method 05 — regime-conditional models | completed | Regime-only (primary Ra) catches I5 but 1.9× nominal; context regression Rc calibrated (0.84 %), 7/7 real faults, I5 + in-band I2 (+0.09 vs M), best attribution |
| [EXP-2026-10-25-013](#exp-2026-10-25-013) | 2026-10-25 | Method 06 — residual-based detectors (VARX, Kalman) | completed | VARX calibrated (0.92 %), wind-down-robust, but a change detector (interior excess ≈ 0; χ² 4.6 %); static S with set-points best PR-AUC so far; D22 interior check, shared tail fix |
| [EXP-2026-10-25-014](#exp-2026-10-25-014) | 2026-10-25 | Method 07 — multivariate control charts (MEWMA, MCUSUM) | completed | MEWMA on S: best I3/I4 so far (interior +0.09 / +0.32 vs S), ≈ 1 notification/week; misses spikes and short faults; E-0.2 best compromise; MCUSUM on S never resets |
| [EXP-2026-10-25-015](#exp-2026-10-25-015) | 2026-10-25 | Method 08 — black-box benchmarks (Isolation Forest, LOF, autoencoder) | completed | White-box better: IF-C 0/7 real faults, PR-AUC 0.20; best benchmark AE-C wins only I4 vs S (+0.08), below E-0.2 there |
| [EXP-2026-10-25-016](#exp-2026-10-25-016) | 2026-10-25 | Final comparison of all methods; hypotheses H1–H4 | completed | E-0.2 top group in 5/6 categories, calibrated, 7/7, 0.27 notif./day; combinations do not dominate; H1 supported, H2 mostly refuted, H3 split refuted / attribution supported, H4 not supported; D23: E-0.2 recommended |
| [EXP-2026-10-26-001](#exp-2026-10-26-001) | 2026-10-26 | Data provenance correction — Kaggle mirror, not the 4TU archive | completed | Copy used = Kaggle mirror; MD5 check not applicable; docs corrected; `py7zr` removed |
| [EXP-2026-10-26-002](#exp-2026-10-26-002) | 2026-10-26 | Literature TODO — Baptista duration classes, Prenger & Ling VPD limits | completed | VPD limits read first-hand (AEX-804-01: < 0.43 / < 0.20 kPa); Baptista full text still inaccessible; VPD < 0.2 kPa windows ⊂ RH > 90 %; H4 unchanged; D24 approved |
| [EXP-2026-10-26-003](#exp-2026-10-26-003) | 2026-10-26 | Set-point leakage check (review issue 1): response test + ablation of S / E-0.2 | completed | 9 of 11 `*_vip` exogenous everywhere; feedback only Automatoes `window_pos_lee_vip`, Digilog `co2_vip`; E-0.2-exo top group in 5/6, 1.08 %, 7/7; leakage ≈ +0.02 on I2; D25 approved |
| [EXP-2026-10-26-004](#exp-2026-10-26-004) | 2026-10-26 | Robustness runs: chronological split and cross-compartment transfer (7 detectors) | completed | Chronological: all miscalibrated (E-0.2-exo 40.6 %, V-exo 7.3 % at α = 1 %); H5 refuted for the state models (2/8 pairs, V-exo only); transfer: context models 11–37 % off-diagonal vs G/M 1.6–2.5 %; H6 partly (V-exo, Rc); D26 approved |
| [EXP-2026-10-26-005](#exp-2026-10-26-005) | 2026-10-26 | Selection stability of the recommended detector (bootstrap of rule R) | completed | Rule R reproduces D23; selects E-0.2 in 98.2 % (15 candidates) and E-0.2-exo in 98.0 % of 2000 paired replicates; H-19b supported; 19c kept as a perspective (D27) |
| [EXP-2026-10-26-006](#exp-2026-10-26-006) | 2026-10-26 | Walk-forward evaluation — weekly refit, deployment estimate (H7) | completed | H7 refuted: E-0.2-exo 7.5 % at 1 % (detection kept, 5 top groups); only G calibrated; D29 pending |
| [EXP-2026-10-26-007](#exp-2026-10-26-007) | 2026-10-26 | Out-of-sample thresholds for the weekly-refit detectors (H8) | completed | H8 supported: E-0.2-exo 1.73 % on test weeks, 5/6 top groups; caveats: 2.7 % over all weeks, 0/4 real faults (fragile threshold); D32 pending |

---

<a id="exp-2026-10-24-001"></a>
## EXP-2026-10-24-001 — Suitability of the Tikrit "Advanced IoT Agriculture" dataset for covariance-based anomaly detection

```yaml
date: 2026-10-24
experiment_id: EXP-2026-10-24-001
status: completed
tags: [dataset-audit, mahalanobis, covariance, synthetic-oversampling, tikrit]
```

### Context

`data/Greenhouse_Plant_Growth_Metrics.csv` (30,000 rows × 14 columns) was the dataset initially present in the
project folder. Mahalanobis-type methods need a covariance matrix Σ estimated from many independent samples:
the usual rule of thumb is n ≥ 5–10·p (n = samples, p = variables).

### Objective

**Goal:** Decide whether this dataset can support the project (multivariate micro-climate anomaly detection).

**Hypothesis:** The dataset contains climate variables (temperature, humidity, light, airflow) with timestamps,
and its 30,000 rows are close to independent, so n_eff ≥ 10·p = 120 for the p = 12 numeric columns.

### Operations

1. **Schema check** — read the header and `documents/about_data_source.txt`.
2. **Group structure** — the documentation lists a batch ID (`Random`: R1–R3) and a class (`Class`: SA, SB, SC, TA, TB, TC).
   Computed counts and the coefficient of variation (CV = std / mean) of every variable within each (Class, Random) group.
   ```python
   df = pd.read_csv("data/Greenhouse_Plant_Growth_Metrics.csv")
   num = df.select_dtypes("number")
   g = df.groupby(["Class", "Random"])[num.columns]
   cv = g.std() / g.mean()
   ```
3. **Nature of the within-group spread** — standardised the residuals inside each group and checked correlation, skewness,
   excess kurtosis and maximum |z|.
   ```python
   res = df.groupby(["Class", "Random"])[list(num)].transform(lambda s: (s - s.mean()) / s.std())
   off = res.corr().values[~np.eye(12, dtype=bool)]
   res.skew(), res.kurt(), res.abs().max()
   ```
4. **Deterministic relations** — compared the dry-matter percentages with the ratios of dry to wet weights on the group means.

### Results

- **No climate variables, no timestamps.** All 12 numeric columns are plant morphology / physiology:
  chlorophyll `ACHP`, height growth rate `PHR`, wet / dry weights (vegetative and root), leaf area `ALAP`,
  leaf number `ANPL`, root diameter `ARD`, root length `ARL`, dry-matter percentages `PDMVG`, `PDMRG`.
- **30,000 rows = 18 groups** (6 classes × 3 batches), 1,625–1,706 rows each, no exact duplicates, no NaN.
- **Within-group spread is small and artificial:**

| Statistic (within groups) | Value |
|---------------------------|-------|
| CV | < 1 % for 9 of 12 variables (e.g. `ALAP` < 0.005 %, `ACHP` 0.02–0.03 %); `AWWGV` 0.6–1.1 %; `ADWR` 0.5–3.7 %; `ADWV` 1.5–14 % |
| \|corr\| between variables | max 0.016, mean 0.005 |
| Skewness | \|·\| ≤ 0.02 |
| Excess kurtosis | \|·\| ≤ 0.04 |
| Max \|z\| | 3.97–4.51 |

  → independent Gaussian jitter around 18 base points.
- **Between-group structure** (18 group means) carries the physics: e.g. corr(`ARD`, `AWWR`) = 0.96,
  corr(`PDMVG`, `ADWV`) = 0.92, corr(`ADWR`, `AWWR`) = 0.88.
- **Ratio identities:** `PDMVG` ≈ `ADWV`/`AWWGV`×100 and `PDMRG` ≈ `ADWR`/`AWWR`×100
  (e.g. SA-R1: 0.21/1.15 = 18.3 % vs `PDMVG` = 18.40 %; 1.71/2.96 = 57.8 % vs `PDMRG` = 57.64 %).

### Interpretation

The dataset is synthetically oversampled. A covariance matrix estimated within groups describes only the injected noise
(≈ diagonal), not plant physiology. For `ADWV` the jitter (CV up to 14 %) is no longer negligible against
between-group differences, so even the 18 group means carry added noise on that variable. Estimated across groups, it rests on n = 18 points for p = 12 variables: n > p, so Σ̂ is
invertible in principle but badly conditioned. In log-space the ratio identities are exactly linear
(log PDMVG = log ADWV − log AWWGV + log 100), which makes Σ singular. A random train/test split would also leak near-copies
across the split.

### Negative Results

- A first summary of this audit (given in conversation on 2026-10-24) stated the within-group CV as "0.01–0.1 %". That was wrong: it is
  correct for most variables, but `ADWR` (≤ 3.7 %) and `ADWV` (≤ 14 %) are larger. Values above come from the per-group CV table.
- The raw CSV was later no longer present in `data/` (not tracked by git), so this entry cannot be re-run locally. Source: Kaggle
  "Advanced IoT Agriculture 2024" (wisam1985).

### Status & Summary

- **Hypothesis refuted** on both counts: no climate variables, and n_eff = 18 instead of 30,000.
- Takeaway: always check the effective sample size before trusting a covariance-based method. Row count is not information content.
- Action: dataset rejected for the project (decision **D2**); Wageningen data adopted (D1).

---

<a id="exp-2026-10-24-002"></a>
## EXP-2026-10-24-002 — EDA step 1: inventory of the WUR Autonomous Greenhouse Challenge, 2nd edition

```yaml
date: 2026-10-24
experiment_id: EXP-2026-10-24-002
status: completed
tags: [eda, data-inventory, autonomous-greenhouse-challenge, data-quality, time-zone, mahalanobis-prerequisites]
```

### Context

Decision D1 selected the WUR Autonomous Greenhouse Challenge, 2nd edition (DOI 10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7, CC0).
This is step 1 of the EDA plan (`METHODOLOGY.md` §3) and a **gate**: `PROJECT.md` §4 had to be revised from its result.
Notebook: `notebooks/00_eda/01_data_inventory.ipynb`. Output: `data/DATA_DICTIONARY.md`.

### Environment

```text
Execution : Linux VM on the user's machine (Ubuntu 22.04.5), folder mounted from C:\dev\Greenhouse_Plant_Growth
Python    : 3.10.12 · pandas 2.3.3 · numpy 2.2.6 · matplotlib 3.10.9   (scipy / scikit-learn not installed there)
Data      : data/raw/ — archive extracted manually; the .7z itself is not kept, so the MD5
            (2a0c7f3332881caef54ca8f4dc60c9a3, from the dataset record) was NOT verified locally
Code      : src/greenhouse_ad/io.py (loader), tests/test_io.py
```

### Objective

**Goal:** Establish what the archive contains — files, compartments, variables, units, time coverage, sampling regularity,
missing data, impossible values, deterministic dependencies — before any modelling.

**Hypotheses:**
- **H-a** The climate variables needed by the framing (temperature, humidity, light intensity, airflow) are **measured** indoors at ≤ 5-min resolution.
- **H-b** All compartments share one regular time grid with no duplicates.
- **H-c** `HumDef` is a deterministic function of `Tair` and `Rhair` (r > 0.99 with a psychrometric recomputation).
- **H-d** Timestamps follow one consistent clock (no daylight-saving shift).

### Operations

1. **File listing.** One folder per compartment (`AICU`, `Automatoes`, `Digilog`, `IUACAAS`, `Reference`, `TheAutomators`),
   each with 7 CSV files, plus `Weather/Weather.csv`, `ReadMe.pdf`, `Economics.pdf` — 46 files, 99 MB.
   Variable definitions and units were taken from `ReadMe.pdf` (17 pages).
2. **Loader.** The first column is an Excel serial date with 5 decimals (0.00347 d = 299.8 s), so it is rounded to the 5-min grid.
   Headers carry a leading `%` and padding spaces.
   ```python
   EXCEL_EPOCH = pd.Timestamp("1899-12-30")

   def read_raw_csv(path, freq="5min"):
       df = pd.read_csv(path, skipinitialspace=True)
       df.columns = [c.strip().lstrip("%").strip() for c in df.columns]
       days = pd.to_numeric(pd.Series(df.pop(df.columns[0]).to_numpy()), errors="coerce")
       df = df.apply(pd.to_numeric, errors="coerce")
       df.index = pd.DatetimeIndex(EXCEL_EPOCH + pd.to_timedelta(days, unit="D")).round(freq)
       return df
   ```
3. **Time grid.** Per compartment: n, start, end, duplicated timestamps, distribution of time steps.
4. **Missing values.** Percent NaN per column and compartment, and whether NaN rows coincide across compartments.
5. **Physical plausibility.** Quantiles (0, 1, 50, 99, 100 %) of 13 key variables, and counts for simple impossibility rules.
   ```python
   rules = {"Tair < 5": d.Tair < 5, "Tair > 35": d.Tair > 35, "Rhair <= 0": d.Rhair <= 0,
            "CO2air < 300": d.CO2air < 300, "CO2air >= 2000": d.CO2air >= 2000}
   ```
6. **HumDef recomputation (H-c)** — Tetens / ideal-gas form, Reference compartment, rows with T > 5 °C and RH > 0 %.
   ```python
   es  = 6.1078 * np.exp(17.27 * T / (T + 237.3))      # hPa
   hd  = 216.7 * es / (T + 273.15) * (1 - RH / 100)    # g/m3
   np.corrcoef(d.HumDef[ok], hd[ok])[0, 1]; (d.HumDef - hd)[ok].agg(["mean", "std"])
   ```
7. **Lamp consistency** — crosstab of `AssimLight` (lamp status) against `Tot_PAR_Lamps` (computed lamp PAR).
8. **Clock check (H-d)** — daily radiation-weighted mean hour of the outdoor global radiation `Iglob`, a proxy for solar noon.
   ```python
   ig = wx.Iglob.clip(lower=0)
   hours = ig.index.hour + ig.index.minute / 60
   centroid = (ig * hours).groupby(ig.index.date).sum() / ig.groupby(ig.index.date).sum()
   ```

### Results

**Coverage (H-b).**

| Item | Value |
|------|-------|
| Compartments | 6 = 5 AI teams + `Reference` (Dutch commercial growers); ReadMe text says "5 compartments" |
| Time span | 2019-12-16 00:00 → 2020-05-30 00:00 (166 days) |
| Rows per 5-min file | 47,809 in every compartment, in Weather and in GrodanSens |
| Steps | 47,808 × exactly 5 min; 0 duplicates; 0 irregular steps |
| Columns | identical 50-column set in all `GreenhouseClimate.csv` |

**Variables (H-a)** — full list in `data/DATA_DICTIONARY.md`.
- Measured indoor state: `Tair` (°C), `Rhair` (%), `CO2air` (ppm), `PipeLow`, `PipeGrow` (°C).
- Actuators: `AssimLight` (HPS lamps, 0/100 %; AICU also 50 %), `VentLee`, `Ventwind`, `EnScr`, `BlackScr` (%), `co2_dos`.
- **Computed, not measured:** `Tot_PAR` (from outdoor PAR × cover and screen transmissivities + lamps), `Tot_PAR_Lamps` (from lamp status).
- **No indoor light sensor; no airflow sensor.**

**Missing values.**

| Column group | NaN |
|--------------|-----|
| Measured climate and actuators | 0.1 % = **71 rows, at identical timestamps in all 6 compartments** (first 2020-02-25 08:35) |
| `*_vip` (realised set-points) | 0.1 % |
| `*_sp` (requested set-points) | sparse: Reference mostly 3–4 % (`t_grow_min_sp` 100 %), AICU 58–98 % |
| `int_*_vip` (LED intensities) | 43–55 %; Reference: 95.1 % NaN when lamps off vs 3.3 % when on |

**Ranges, Reference compartment.**

| Variable | min | p1 | p50 | p99 | max |
|----------|-----|----|-----|-----|-----|
| `Tair` (°C) | −1.0 | 13.8 | 22.8 | 30.0 | 34.3 |
| `Rhair` (%) | −22.2 | 44.4 | 85.3 | 96.3 | 99.2 |
| `CO2air` (ppm) | −499 | 429 | 632 | 979 | 1224 |
| `HumDef` (g/m³) | 0.2 | 0.7 | 2.9 | 14.8 | 32.1 |

Extremes over all compartments: `Tair` max 37.2 °C, `CO2air` max 2000 ppm, `Tot_PAR` max 1090 µmol/(m²·s).

**Impossibility rules (count of 5-min rows).**

| Compartment | Tair < 5 | Tair > 35 | Rhair ≤ 0 | CO2air < 300 | CO2air ≥ 2000 |
|-------------|----------|-----------|-----------|--------------|---------------|
| Reference | 2 | 0 | 3 | 9 | 0 |
| AICU | 0 | 0 | 0 | 0 | 14 |
| Automatoes | 0 | 334 | 0 | 0 | 0 |
| Digilog | 0 | 97 | 0 | 35 | 0 |
| IUACAAS | 0 | 92 | 0 | 0 | 0 |
| TheAutomators | 0 | 7 | 0 | 0 | 0 |

**HumDef (H-c).** r = **0.9975**; residual mean −0.013 g/m³, sd 0.219 g/m³.

**Lamps.** Reference: 828 rows with `AssimLight = 100` but `Tot_PAR_Lamps` ≈ 0 (915 rows at ≈ 100, the rest higher).

**Clock (H-d).** Radiation-weighted mean hour (local timestamps):

| Period | Mean hour |
|--------|-----------|
| Dec 2019 (monthly median) | 12.65 |
| Jan 2020 | 12.83 |
| Feb 2020 | 12.95 |
| Mar 2020 | 12.80 |
| 28 Mar · 29 Mar · **30 Mar** · 31 Mar | 12.93 · 12.92 · **13.84** · 13.77 |
| Apr 2020 · May 2020 | 13.73 · 13.68 |

**Other files.** CropParameters 23 rows (weekly); Production 24 rows, one date parses to 2019-02-14 (entry error);
Resources 166 daily rows; LabAnalysis 10 rows; TomQuality 8 rows whose time column parses to 1900 and whose header contains a tab.

### Interpretation

- The Dec → Feb drift of the solar-noon proxy (+18 min) matches the equation of time, and its winter value fits CET (UTC+1)
  at Bleiswijk (≈ 4.5° E: solar noon ≈ 12:42 CET ± equation of time). The +0.9 h jump is daylight saving. It appears between
  29 and 30 March, although the legal switch was 29 March 2020 at 02:00, and the grid has no 1-hour gap. So the time index was
  probably generated as a regular sequence after the fact. Where the "missing hour" went must be found in step 2.
- Because light and airflow exist only as actuator states or computed values, the monitored state is reduced to what is measured:
  **X = {Tair, Rhair, CO2air}** (+ pipe temperatures, pending). Lamps, vents, screens, heating set-points and weather become
  **context C**. The anomaly question becomes: *is the measured state consistent with what the context implies?*
  This is the setting where regime-conditional and residual-based methods (branches 05, 06) should beat plain Mahalanobis (proposal **D6**).
- `HumDef` must not enter Σ together with `Tair` and `Rhair` (near-singular). Its residual against the recomputation is
  itself a physics consistency check. The 0.22 g/m³ sd could come from a different saturation formula used by the process
  computer, or from sensor timing.
- Impossible values (negative RH and CO₂) are real faults. They are the only ground-truth anomalies in the dataset, so cleaning
  must **flag, not delete** them (decision **D7**).

### Negative Results

- **H-a refuted** (partially): temperature and humidity are measured, light and airflow are not. The original framing
  ("temperature, humidity, light intensity, airflow") had to be reformulated.
- **H-d refuted**: timestamps are local time with a daylight-saving shift, inside a gap-free grid.
- **Automated download failed**: 4TU.ResearchData refused programmatic access (proxy refusal from both shells;
  `robots_disallowed` for the file-list API). Root cause: host not allow-listed / robots policy. Workaround: manual download.
- **Archive integrity not verified**: only the extracted files are kept, so the published MD5 could not be checked.
- **Documentation inconsistency**: the ReadMe says "5 compartments", the archive has 6 folders (the Reference is the sixth).

### Status & Summary

- **H-b confirmed** (one regular grid) and **H-c confirmed** (HumDef derived, r = 0.9975); **H-a and H-d refuted**.
- Main takeaway: the dataset is clean and well aligned, but it measures fewer climate variables than the framing assumed.
  The project is reformulated as consistency between measured state and context.
- Next: EDA step 2 (data quality), starting with the daylight-saving correction.

### Next Steps

1. Locate the daylight-saving switch precisely (e.g. lag of indoor `Tot_PAR` vs outdoor `PARout`, before vs after); define the correction in `clean.py`.
2. Explain the 828 lamp-on / zero-lamp-PAR rows (Q9).
3. Classify AICU `CO2air = 2000` (sensor ceiling vs dosing) and the `Tair > 35 °C` episodes (strategy vs fault) using vents and weather (Q8).
4. Build `qc_flag` columns (D7).
5. Ask the user to keep the `.7z` to verify the MD5.

### References

- Dataset record: <https://data.4tu.nl/articles/_/12764777/2> · DOI 10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7
- `data/raw/ReadMe.pdf` — parameter descriptions and units
- `notebooks/00_eda/01_data_inventory.ipynb`, `data/DATA_DICTIONARY.md`
- Related: EXP-2026-10-24-001 (why this dataset replaced the Tikrit data)

---

<a id="exp-2026-10-24-003"></a>
## EXP-2026-10-24-003 — EDA step 2: data quality and cleaning rules

```yaml
date: 2026-10-24
experiment_id: EXP-2026-10-24-003
status: completed
tags: [eda, data-quality, daylight-saving, sensor-faults, cleaning]
```

### Context

EXP-2026-10-24-002 left seven open flags (`DATA_DICTIONARY.md` §6): a daylight-saving shift inside a gap-free grid,
a 71-row outage, lamp status vs lamp PAR (Q9), AICU CO₂ = 2000 ppm and Tair > 35 °C (Q8), and impossible values.
Step 2 of `METHODOLOGY.md` §3 turns them into cleaning rules, under D7 (flag, don't delete).
Notebook: `notebooks/00_eda/02_data_quality.ipynb`. Output: `src/greenhouse_ad/clean.py`, `tests/test_clean.py`, `DATA_DICTIONARY.md` §7.

### Environment

```text
Execution : Windows 11, uv-managed .venv (uv 0.11.8)
Python    : 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · matplotlib 3.11.2
Code      : src/greenhouse_ad/clean.py; notebook executed end-to-end with jupyter nbconvert (saved without outputs)
```

### Objective

**Goal:** Decide, for each step-1 flag, whether it is a fault, a censored value, an artefact or real behaviour, and encode the decision.

**Hypotheses:**
- **H-e** The clock changes at the legal time (2020-03-29 02:00), and the 29 March NaN block is the non-existent hour.
- **H-f** All step-1 impossibility rules (`Tair < 5`, `Tair > 35`, `Rhair ≤ 0`, `CO2air < 300`, `CO2air ≥ 2000`) mark sensor faults.
- **H-g** Faults are isolated single-variable values, so range checks are sufficient to flag them.
- **H-h** At least one climate sensor is stuck (long constant runs).

### Operations

1. **Outages** — runs of all-NaN rows in Weather and each compartment.
2. **Clock** — per day, midpoint of first/last `Iglob > 10 W/m²` minus solar noon in UTC (lon 4.53° E, equation-of-time approximation):
   ```python
   mid = (h(up.min()) + h(up.max())) / 2
   offset = mid - (12 - LON / 15 - eot / 60)
   ```
   then the largest night-time 5-min steps of `Tout`, `Rhout`, `AbsHumOut` between 29 Mar 19:00 and 30 Mar 06:25 (scaled by the night p99).
   A first attempt maximising the correlation between `Iglob` and sin(solar elevation) over offsets was too cloud-sensitive (daily optima 0–3 h) and was dropped.
3. **Lamps** — crosstab of lamps on × `Tot_PAR_Lamps < 1` × all LED intensities NaN, and position of these runs in the lamp cycle.
4. **CO₂** — value counts at the top of AICU's range vs set-point `co2_vip`; context (vents, dosing, radiation) of `CO2air < 350`.
5. **Tair > 35 °C** — episodes with radiation, lamps, vent set-point and step size.
6. **Glitches** — pooled quantiles of |5-min steps|; inspection of every step > 5 °C / 25 %; spike-and-return rule
   ```python
   med = x.rolling(7, center=True, min_periods=4).median()
   glitch = (x - med).abs() > limit          # Tair 5 °C, Rhair 25 %
   ```
   A generic Hampel filter (8 × rolling MAD) was tried first and dropped: 95–875 flags per variable and compartment, mostly real control transients.
7. **Stuck sensors** — longest run of identical consecutive values; fraction of exact zeros in pipe temperatures.
8. **Rules applied** (`clean.qc_reasons`) and real-fault events extracted.

### Results

**Outages.** 71 shared NaN rows = 40 on 25 Feb (6 bursts) + 14 on 29 Mar 01:50–02:55 + 16 on 30 Mar 06:30–07:45 + 1 final row.

**Clock.**

| Period | Midpoint − solar noon (UTC), h |
|--------|-------------------------------|
| weekly medians Dec → 29 Mar | 0.91 – 1.09 |
| 26 · 27 · 28 · **29** Mar | 0.99 · 1.04 · 1.05 · **1.01** |
| **30** · 31 Mar · 1 Apr | **2.10** · 2.02 · 1.99 |
| weekly medians Apr → May | 2.01 – 2.07 |
| after `to_utc`, monthly medians | −0.04 … 0.03 |

Largest night-time step 29→30 March: 1.25 × night p99 → no hidden jump.

**Lamps.** Lamps on & `Tot_PAR_Lamps ≈ 0` ⇔ lamps on & all LEDs NaN, exactly, in Reference (828), AICU (772), Automatoes (605), Digilog (788), IUACAAS (450).
82–96 % of these runs end at a lamps-off transition. TheAutomators: 1,061 lamps-on/LED-NaN rows, all with non-zero PAR.

**CO₂.** AICU: 2000 ppm appears 14 times; the five values below it appear once each (1890–1974); `co2_vip` ≤ 1000. 7 March: 45-min plateau with dosing at maximum and vents at 1 %.
Digilog `CO2air < 350`: 714 rows, all in May, mean vent 5.6 %, no dosing, mean `Iglob` 575 W/m², minimum 257 ppm.

**Tair > 35 °C.** Automatoes 334 rows / 59 episodes, Digilog 97 / 60, IUACAAS 92 / 45, TheAutomators 7 / 1 — all in May; mean `Iglob` 333–804 W/m²;
lamps off; vent set-point 34.4–35.9 °C; max |ΔTair| within ±0.5 °C of the compartment's p99.9.

**Steps and glitches.** Pooled p99.99 of |5-min step|: Tair 5.07 °C, Rhair 18.6 %, CO2air 728 ppm.
Steps > 5 °C outside Reference glitches are monotone (Reference 18:05 evening drops of ≈ 10 °C on most days; vent openings).
Spike-and-return flags with 5 °C / 25 %: Reference Tair 11, Rhair 5; **0 in the other five compartments**.
With a 20 % RH limit, one AICU row (2020-05-20 13:00 UTC) was flagged; inspection showed a coherent vent-closing response (RH and CO₂ rising together), so the limit was raised to 25 %.

**Stuck sensors.** Longest identical run: Tair ≤ 20, Rhair ≤ 19, CO2air ≤ 9 steps. Pipes: exactly 0 °C in 27–96 % of rows.

**Rules applied (UTC grid, 47,797 rows).** See `DATA_DICTIONARY.md` §7. Hard faults only in Reference: 6 events, 43 rows incl. halo, 16 Dec → 31 Jan.
During the 30 January Tair dropout (16.6 → −1.0 °C) `PipeLow` rises 32 → 67 °C with `t_rail_min_vip` = 0: the controller heated on a false reading.

### Interpretation

- The logger clock was changed (by hand or by a restart) on Monday 30 March around 06:30 CET, during an outage, not at the legal time.
  The 29 March NaN block matches the non-existent local hour, so the export grid was probably built in local time and left those labels empty.
  UTC is the only unambiguous index (decision **D8**, approved).
- Three of five step-1 rules flag **real behaviour**: crop CO₂ uptake, a hot-climate strategy and a sensor ceiling.
  Treating them as faults would have taught the detectors that legitimate strategies are anomalies.
- Real faults are **events on the measuring box**, not isolated values: neighbouring values within the physical range are also wrong,
  several variables fail together, and the controller propagates the fault into actuators. This is the correlation-breaking
  anomaly of H1 — and it is why the halo exists.
- Separating hard / censored / suspect (decision **D9**, approved) keeps the real-fault test set honest: only events whose fault status is certain count as labels.

### Negative Results

- **H-e refuted**: the clock change is at 30 March 06:30–07:45, not at the legal time.
- **H-f refuted** for 3 of 5 rules: `Tair > 35` (strategy), `CO2air < 300` above 0 (crop uptake), `CO2air ≥ 2000` (censored, not wrong).
- **H-g refuted**: faults span 1–4 steps and several variables; range checks catch only the tip.
- **H-h refuted**: no stuck climate sensor.
- Two approaches failed and were abandoned: correlation-based clock fit (cloud noise) and a generic Hampel spike filter (flags control transients).

### Status & Summary

- **Completed.** Takeaway: most "impossible" values were real; the true faults are rare, short, multivariate events, all in Reference.
- `clean.py` is the shared cleaning layer: UTC conversion, LED fill, rain rounding, per-variable QC reasons.
- Next: EDA step 3 (univariate distributions on unflagged rows).

### Next Steps

1. ~~Confirm D8 (UTC index) and D9 (QC taxonomy)~~ → approved 2026-10-24.
2. Q11 — Reference 2020-01-08 Tair ramp to 34.3 °C: check against vents, screens and weather in step 5.
3. Q12 — test whether `co2_spike` rows follow `co2_dos` pulses (step 5).
4. Pipe temperature 0 = off: encode as on/off + temperature when pipes are assigned to X or C (Q7).

### References

- `notebooks/00_eda/02_data_quality.ipynb`, `src/greenhouse_ad/clean.py`, `tests/test_clean.py`, `data/DATA_DICTIONARY.md` §7
- Related: EXP-2026-10-24-002 (flags inherited from step 1)

---

<a id="exp-2026-10-24-004"></a>
## EXP-2026-10-24-004 — EDA step 3: univariate distributions and band calibration

```yaml
date: 2026-10-24
experiment_id: EXP-2026-10-24-004
status: completed
tags: [eda, univariate, calibration, data-splits, seasonality]
```

### Context

Step 3 of `METHODOLOGY.md` §3: distributions of X = {Tair, Rhair, CO2air} per compartment and regime, and candidate
bands for the univariate baseline (§4.1). Input: `clean.clean_climate` (UTC, D8), rows unflagged in all of X (D9).
Regimes: lamps = `AssimLight > 0`, daylight = outdoor `Iglob > 10 W/m²`. Notebook: `notebooks/00_eda/03_univariate.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy (uv.lock) · matplotlib 3.11.2
Code      : notebook only (no new package code); executed end-to-end with jupyter nbconvert, saved without outputs
```

### Objective

**Goal:** Choose band type, transformation and regime conditioning for a univariate baseline, and check that bands fitted on
training data are calibrated on held-out clean data.

**Hypotheses:**
- **H-i** Within a lamps × daylight regime, each variable is close to Gaussian.
- **H-j** Regime-conditional bands are better calibrated than global bands.
- **H-k** Bands fitted on the chronological training block (first 60 %) keep their nominal exceedance (1 %) on the clean validation and test blocks.

### Operations

1. Shape per compartment × variable × regime: mean, sd, skewness, excess kurtosis, % beyond mean ± 3 sd, Sarle bimodality coefficient.
2. `logit(RH/100)` vs raw RH: skewness and kurtosis.
3. Seasonal drift: daily medians; monthly medians per regime (Reference).
4. Calibration: train 0.5/99.5 % quantile bands → exceedance on val/test, for the chronological 60/20/20 split and a blocked split
   (7-day blocks train-train-train-val-test, 1-day buffer each side of val/test blocks; shares 58 / 20 / 17 / 5 %), for raw X and for
   set-point-relative variables (`Tair − t_heat_vip`, `Tair − t_ventlee_vip`, `CO2air − co2_vip`).
   ```python
   lo, hi = np.nanquantile(x[train], [.005, .995])
   exceed = 100 * np.mean((x[held] < lo) | (x[held] > hi))
   ```
5. Candidate bands under the blocked split, Bonferroni α/p (α = 1 %, p = 3): Gaussian, Gaussian + logit RH, quantile, and both per regime;
   per-variable and joint ("any variable") exceedance on val + test.

**Bug found and fixed during the run:** the first blocked-split implementation decided block roles from an array it was modifying,
so buffered train days turned neighbouring train blocks into buffers (48 % train / 15 % buffer instead of 58 / 5 %).
Block roles are now taken from a fixed pattern; all numbers below come from the corrected version.

### Results

**Shapes (unflagged rows).**

| Variable | Within-regime shape | sd ratio within-regime / overall |
|----------|---------------------|----------------------------------|
| Tair | skew −1.1 … 1.2, mostly \|skew\| < 0.6 | 0.57 – 0.76 |
| Rhair | skew −0.2 … −2.3, excess kurtosis up to 7.4; 1.5–3 % beyond 3 sd | 0.74 – 0.92 |
| CO2air | skew −0.6 … 1.5; lamps on ⇒ +100–300 ppm (dosing) | 0.74 – 0.92 |

`logit(RH)`: skew −1.1 … −2.2 → −0.1 … −1.0; excess kurtosis 0.6 … 6.4 → −0.5 … 1.4.

**Regime shares.** Lamps on in ≈ 70–80 % of rows Dec–Feb, 15–46 % in April, 0–15 % in May.

**Drift.** Reference lamps-on CO₂ ≈ 630 ppm (Dec–Feb) → ≈ 900 ppm (April); night Tair 14.3 °C (Dec) → 20.2 °C (May).
All compartments: start-up phase until ≈ 30 December (daily median RH 62–77 % vs 85–90 % afterwards).

**Calibration of training bands (nominal 1 %), median [max] over compartments.**

| Feature | chron. val | chron. test | blocked val | blocked test |
|---------|-----------|-------------|-------------|--------------|
| Tair | 3.6 [16.2] | 12.2 [27.3] | 1.0 [4.2] | 0.0 [2.9] |
| Rhair | 7.1 [13.0] | 7.8 [26.9] | 2.3 [4.3] | 0.1 [1.3] |
| CO2air | 4.2 [43.1] | 13.7 [25.4] | 1.1 [4.7] | 1.3 [1.7] |
| Tair − t_heat_vip | 1.2 [8.9] | 8.3 [19.3] | 1.8 [3.5] | 0.8 [1.4] |
| Tair − t_ventlee_vip | 0.9 [7.4] | 2.8 [16.1] | 0.9 [6.6] | 0.7 [1.8] |
| CO2air − co2_vip | 10.7 [18.8] | 4.3 [30.5] | 0.5 [1.8] | 0.5 [0.8] |

**Candidate bands, blocked split, median over compartments** (nominal 0.33 % per variable, ≤ 1 % joint):

| Band | Tair | Rhair | CO2air | any |
|------|------|-------|--------|-----|
| Gaussian | 0.05 | 1.15 | 0.56 | 1.86 |
| **Gaussian + logit RH** | 0.05 | **0.28** | 0.56 | **1.32** (0.66 – 4.30) |
| Quantile | 0.10 | 0.66 | 0.65 | 1.37 (1.28 – 3.75) |
| Gaussian per regime | 0.68 | 0.39 | 0.51 | 2.32 |
| Quantile per regime | 1.03 | 0.84 | 0.97 | 2.80 |

### Interpretation

- The dominant source of "abnormality" in clean held-out data is **seasonal and strategy drift**, not distribution shape.
  A chronological split makes every method trained on winter look miscalibrated in May, which would confound H2
  (it tests regimes and autocorrelation, not drift). A blocked split puts every season in train, val and test (decision **D10**, approved);
  the realistic "past → future" setting stays as a separate robustness experiment.
- Expressing climate relative to realised set-points removes part of the drift (strategy changes) but not all (weather, crop growth).
  Set-points are better used as context in conditional / residual methods (branches 05–06) than as fixed offsets.
- Regime conditioning helps *location* but not *calibration* of marginal bands: smaller per-regime samples and within-regime drift
  outweigh the tighter spread. This does not settle regimes for the multivariate model (step 6).
- Even with the blocked split the joint rate is ≈ 1.3–1.4 % instead of ≤ 1 %, and val and test weeks disagree strongly.
  Autocorrelation makes a few weeks a small effective sample; step 4 must quantify it before exceedance rates are trusted.

### Negative Results

- **H-i partly refuted**: Tair is near-Gaussian within a regime; Rhair is not (bounded, left-skewed); CO₂ is skewed in several regimes.
- **H-j refuted**: regime-conditional univariate bands are worse calibrated (joint 2.3–2.8 % vs 1.3–1.4 %).
- **H-k refuted**: chronological-split bands exceed 2–27 % on the test block, 1 % nominal.
- Bug in the first blocked-split implementation (see Operations) — caught by checking the split shares against the design.

### Status & Summary

- **Completed.** Takeaway: the protocol, not the method, was the first thing to break — seasonal drift invalidates calibration
  under the planned chronological split. D10 (blocked split) and D11 (logit RH) approved 2026-10-24.
- Next: EDA step 4 (temporal structure): autocorrelation decay → buffer length, effective sample size.

### Next Steps

1. ~~User decision on D10 and D11~~ → approved 2026-10-24; `METHODOLOGY.md` §2.1–2.2 updated. Implement the split in the shared pipeline.
2. Step 4: ACF per variable and regime → buffer length; block-bootstrap confidence intervals for exceedance rates.
3. Q13: decide whether the start-up phase (to ≈ 30 Dec) is excluded from fitting.

### References

- `notebooks/00_eda/03_univariate.ipynb`
- Related: EXP-2026-10-24-003 (cleaning rules and QC flags used here)

---

<a id="exp-2026-10-24-005"></a>
## EXP-2026-10-24-005 — EDA step 4: temporal structure, buffer length and resampling step

```yaml
date: 2026-10-24
experiment_id: EXP-2026-10-24-005
status: completed
tags: [eda, autocorrelation, data-splits, effective-sample-size, resampling]
```

### Context

D10 (blocked split) needs a buffer length; the resampling step is open (Q4); and EXP-2026-10-24-004 left a question:
are the step-3 false-alarm rates (1.3–1.4 % at 1 % nominal) significantly off, given autocorrelation?
Notebook: `notebooks/00_eda/04_temporal.ipynb`. X = {Tair, logit RH, CO2air} (D11), flagged values interpolated for ACF only.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · statsmodels (uv.lock)
Code      : notebook only; executed end-to-end with jupyter nbconvert, saved without outputs
```

### Objective

**Goal:** Fix buffer length and sampling step from measured time dependence, and attach honest uncertainty to rate metrics.

**Hypotheses:**
- **H-l** After removing the slow level and the daily profile, the anomaly decorrelates (ρ < 0.1) within 1 day.
- **H-m** A longer buffer measurably changes held-out exceedance (i.e. there is day-scale leakage).
- **H-n** The 5-min series is oversampled: 15-min or 30-min means keep the information needed for detection.
- **H-o** With ≈ 17,500 held-out rows per compartment, rate estimates are precise to ≈ ±0.2 pp.

### Operations

1. Decomposition x = slow (centred 24-h mean) + diurnal (weekly mean daily profile) + anomaly; variance shares.
2. ACF of raw series (3 days), of the anomaly (decorrelation lags, integral time scale τ = 1 + 2 Σ ρₖ up to the first zero), of daily means.
3. ADF and KPSS on daily means and hourly anomalies.
4. Step-3 baseline (global Gaussian bands, logit RH, Bonferroni α/3, α = 1 %) on the blocked split with 1-day buffer:
   ACF of the alarm indicator → n_eff = n / τ; 95 % intervals by bootstrap over days and over weekly blocks (B = 2000, seed 0).
5. Buffer 0, 1, 2, 3 days → held-out exceedance; with no buffer, exceedance by distance (days) to the nearest training day.
6. Reference real faults (step 2) at 5/15/30/60-min means: median deviation from the centred 7-bin median at fault bins,
   relative to the 99.9th percentile of the same statistic elsewhere.
   A first version scaled by a robust sd (MAD) failed for Tair: at 0.1 °C resolution the median deviation is 0 → infinite ratios.

### Results

**Variance shares (18 series).** Daily profile 36–87 %, slow level 10–47 %, anomaly 3–33 % (CO₂ highest);
fluctuations < 15 min = 1–13 % of the anomaly.

**Anomaly memory.** Lag-1 ρ 0.79–0.97; ρ < 1/e after 35–140 min; ρ < 0.1 after 155–245 min; τ = 20–46 steps; ρ(24 h) −0.09 … 0.11.

**Daily means.** ρ₁ 0.77–0.93, ρ₂ 0.61–0.88, ρ₇ 0.09–0.69, ρ₁₄ −0.18 … 0.51.

**Stationarity.** Hourly anomaly: ADF p < 0.001 and KPSS not rejected in all 12 series tested. Daily means: KPSS rejects in 8 of 12.

**Rate precision (step-3 baseline, held-out ≈ 17,500 rows each).**

| Compartment | rate % | alarm τ | n_eff | i.i.d. CI95 | day-block CI95 | week-block CI95 |
|-------------|--------|---------|-------|-------------|----------------|-----------------|
| Reference | 0.86 | 23 | 774 | ±0.14 | 0.31 – 1.57 | 0.19 – 1.69 |
| AICU | 1.02 | 10 | 1,793 | ±0.15 | 0.63 – 1.48 | 0.31 – 1.76 |
| Automatoes | 2.39 | 61 | 286 | ±0.23 | 0.82 – 4.38 | 0.22 – 6.46 |
| Digilog | 4.30 | 82 | 213 | ±0.30 | 1.78 – 7.04 | 0.52 – 11.20 |
| IUACAAS | 1.62 | 63 | 279 | ±0.19 | 0.42 – 3.31 | 0.00 – 4.19 |
| TheAutomators | 0.66 | 10 | 1,713 | ±0.12 | 0.33 – 1.05 | 0.14 – 1.27 |

**Buffer.** Exceedance at buffer 0/1/2/3 days changes by ≤ 0.50 pp (largest: Automatoes 2.61 → 2.11 %); training share 63 / 58 / 52 / 47 %.
With no buffer, held-out days 1 day from training have lower exceedance than days 3 days away in 5 of 6 compartments
(e.g. TheAutomators 0.04 vs 0.69 %, AICU 0.58 vs 0.93 %; Reference equal at 0.08 %).

**Resampling (Reference faults).** Ratio of fault deviation to normal p99.9: Tair 7.3 / 1.7 / 0.9 / 0.5 and RH 12.4 / 4.2 / 3.0 / 1.4
at 5 / 15 / 30 / 60 min.

### Interpretation

- The short-term anomaly has a memory of a few hours; daily levels carry weeks of persistence (weather spells, crop growth,
  strategy). The blocked split (D10) shares that seasonal state on purpose; the buffer only has to separate anomalies.
- Days adjacent to training data look slightly better calibrated — a mild, honest optimism of the blocked split from
  day-level persistence. Its effect on the overall rate is below the measurement noise, and lengthening the buffer costs
  training data without measurable gain. The chronological robustness run (D10) bounds the pessimistic side.
- 5-min data are oversampled for the slow dynamics but not for faults: the only real faults last 1–4 steps and vanish at
  30-min resolution. Keeping 5 min also keeps detection delay at its finest.
- The precision of a false-alarm rate is set by the number of independent alarm *runs*, not rows. The step-3 excess over
  nominal is not significant for 5 of 6 compartments (Digilog is the exception at day-block level).
  Every calibration metric must carry a block-bootstrap interval; comparisons should pool compartments.
- 67–97 % of the variance is predictable structure (level + daily profile). A Mahalanobis distance on raw X therefore mostly
  scores the time of day and season — a concrete mechanism behind H2 and an argument for residual-based scoring (branch 06).

### Negative Results

- **H-l confirmed** (ρ < 0.1 within ≈ 4 h); not a negative result, but the *daily* persistence is far longer than expected (ρ₇ up to 0.69).
- **H-m refuted at the scale that matters**: a measurable but small adjacency effect, ≤ 0.5 pp on the overall rate.
- **H-n refuted**: coarser steps hide the real faults.
- **H-o refuted**: i.i.d. intervals (±0.12–0.30 pp) understate the uncertainty ≈ 10×; n_eff is 1–10 % of the row count.
- Robust-sd scaling of fault visibility failed for Tair (zero MAD at sensor resolution); replaced by a percentile reference.

### Status & Summary

- **Completed.** Takeaway: the data have short anomaly memory but long level memory; 1-day buffer, 5-min step, and
  block-bootstrap intervals for every rate (decision **D12**, approved 2026-10-24).
- Next: EDA step 5 (actuator response, lags, regime definition).

### Next Steps

1. ~~User decision on D12~~ → approved 2026-10-24; `METHODOLOGY.md` §2.2 and §2.4 updated. Implement the split.
2. Step 5: cross-correlation of X with lamps, vents, heating, screens and weather; Q3, Q7, Q11, Q12.
3. Revisit the leakage check for dynamic models (branch 06) once their memory is known.

### References

- `notebooks/00_eda/04_temporal.ipynb`
- Related: EXP-2026-10-24-004 (blocked split and baseline bands evaluated here)

---

<a id="exp-2026-10-25-001"></a>
## EXP-2026-10-25-001 — EDA step 5: actuator response, regimes, pipe temperatures, open fault questions

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-001
status: completed
tags: [eda, actuators, cross-correlation, regimes, data-quality, humdef, co2-dosing]
```

### Context

Conditional methods (branch 05) need a regime definition (Q3); D6 left the heating-pipe temperatures undecided between
X and C (Q7); EDA 02 left two fault questions open — the Reference Tair ramp to 34.3 °C on 2020-01-08 (Q11) and the
one-sample CO₂ spikes (Q12). Notebook: `notebooks/00_eda/05_actuator_response.ipynb`. X = {Tair, logit RH, CO2air}
via the new shared `features.monitored`; flagged rows set to NaN. The data come from closed-loop control: actuators
react to X and switch together with set-point changes, so all responses describe the controlled system.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · statsmodels 0.15.0 · matplotlib 3.11.2
Code      : notebook + src/greenhouse_ad/clean.py (new rule humdef_mismatch, humidity_deficit); executed end-to-end with
            jupyter nbconvert --execute --inplace (outputs saved)
```

### Objective

**Goal:** Measure the climate response to each actuator and its lag; derive regimes, the role of the pipe temperatures,
and answers to Q11/Q12.

**Hypotheses:**
- **H-p** Lamps, vents and dosing change X within 30 min; heating is slower.
- **H-q** A small set of exogenous regimes (sun, lamps) explains most of the regime-related variance of X, and the
  correlation structure of X differs between those regimes.
- **H-r** The pipe temperatures behave like controller outputs (commanded, reacting to Tair), not like climate states.
- **H-s** The 2020-01-08 Tair ramp is a grower strategy (it follows a set-point ramp), not a fault.
- **H-t** The CO₂ spikes are sampling faults (unrelated to dosing, either sign).

### Operations

1. Actuator inventory: zero share, distinct values, lamp use by month.
2. Cross-correlation of 5-min changes Δactuator(t) vs ΔX(t + k), k = −24 … +24 steps, for lamps→Tair, lee vent→Tair/RH,
   dosing→CO₂, pipes→Tair.
3. Event-aligned means x(t + k) − x(t − 1) for switching events (threshold crossed after ≥ 1 h on the other side, held
   ≥ 30 min): lamps on/off, dosing on, lee vent > 5 %, rail pipe on.
4. Regime candidates scored by η² (share of variance explained by regime means): sun (Iglob > 10 W/m²), lamps, sun × lamps,
   heating, vents, blackout; hour of day and month as references. Correlations of X within the sun × lamps regimes;
   regime occupancy by month and by blocked-split set.
5. Pipes: off share, set-point tracking while on, lag-0 correlation with ΔTair; the 2020-01-30 Tair dropout.
6. Q11: |HumDef − humidity_deficit(Tair, Rhair)| per compartment (Tetens + ideal gas); the 2020-01-08 window against
   set-points, actuators and the other compartments; longest runs of 5-min Tair changes of ±0.15…0.35 °C.
7. Q12: CO₂ spikes vs dosing state, dosing starts (±2 steps), lamps, sign; p99 |ΔCO₂| with and without dosing.

### Results

**Lags (ΔX on Δactuator).** Lamps → Tair: peak at +5–10 min, r 0.09–0.27. Lee vent → Tair: r = +0.04…+0.44 at k = 0,
−0.21…−0.44 at k = +1. Lee vent → logit RH at k = −1: +0.20…+0.35 in 4 compartments. Dosing → CO₂: peak at k = 0, r 0.27–0.38.
Rail pipe → Tair: −0.03…−0.12 at k = 0, negative also at k = −1.

**Event responses.** Lamps on: Tair +1.5–2.1 °C after 30 min (all 6). Dosing on: CO₂ +65–120 ppm after 30 min.
Lamps off: Tair −0.9 … −7.2 °C after 3 h depending on strategy. Rail pipe on: Tair ≤ 0.5 °C within 1 h, +0.2–1.5 °C after 3 h.

**Regimes (η², median over compartments, Tair / logit RH / CO₂).**

| Regime | Tair | logit RH | CO₂ |
|--------|------|----------|-----|
| sun | 46 % | 19 % | 1 % |
| lamps | 4 % | 2 % | 20 % |
| **sun × lamps** | **63 %** | **27 %** | **21 %** |
| heating on | 5 % | 6 % | 1 % |
| lee vent open | 2 % | 10 % | 6 % |
| blackout closed | 23 % | 19 % | 1 % |
| (ref) hour of day | 61 % | 33 % | 29 % |
| (ref) month | 9 % | 26 % | 17 % |

Within-regime correlations change sign: Reference ρ(T, CO₂) +0.39 night vs −0.25 day; TheAutomators ρ(T, RH) −0.54 day
vs +0.17 night+lamps; Digilog ρ(T, CO₂) −0.60 day vs +0.10 day+lamps. Lamp regimes: ≈ 70 % of rows in Dec–Feb, ≈ 6 % in May;
split sets have similar regime mixes (each regime 16–29 % per set).

**Pipes.** Off (= 0) 27–96 % of rows; smallest non-zero 9–22 °C. While on with a minimum set-point active, > 3 °C below it
in ≤ 1.1 % of rows. 2020-01-30: pipe 32 → 67 °C in response to the faulty Tair reading.

**Q11.** |HumDef − f(Tair, RH)|: median 0.02 g/m³, max 0.07–0.08 in every AI compartment; Reference p99.9 2.79, max 37.
On 2020-01-08 07:50–10:25 HumDef = 0.3–0.4 g/m³ while the logged Tair/RH imply 2.8–5.8; logged Tair rises at a constant
≈ 3 °C/h (39 consecutive ramp steps; longest elsewhere 10–14) to 34.3 °C, then −11 °C in one step; heating at full power
(pipe ≈ 65 °C), vents shut, logged Tair 2–4 °C above the heating set-point; other compartments 22–25 °C. 10:40–11:20:
vents open to 83 %, heating off, HumDef still off by ≈ 1.1 g/m³. Only other mismatch episode: Reference 2019-12-16
11:05–14:05. With the rule `humdef_mismatch` (> 0.5 g/m³ → hard fault on Tair, Rhair): Reference real-fault events
6 → 7, rows 43 → 109; no flags in other compartments.

**Q12.** All 71 spikes upward. AICU (61): 98 % during dosing (65 % of all rows), 30 % within ±2 steps of a dosing start
(8 %), 100 % lamps on (49 %). Automatoes and IUACAAS similar. p99 |ΔCO₂| during dosing 99–265 ppm vs 61–116 ppm otherwise.

### Interpretation

- All actuator effects relevant to detection play out within ≈ 1 h — far inside the 1-day buffer (D12).
- Vents and pipes are in a **feedback** loop with X (they react within the same 5-min step). Using them as regime labels
  would condition on the anomaly; they belong in context for residual models. Sun is exogenous and lamps follow a light
  strategy, so **sun × lamps** is the defensible regime definition (D13, proposed). It matches the hour of day for Tair
  with 4 classes instead of 24.
- The sign changes of within-regime correlations mean a pooled Σ averages incompatible structures — a concrete mechanism
  behind H2, to be quantified in step 6. EDA 03 showed regime-conditional *univariate* bands do not help calibration, so any
  benefit of regimes must come from the covariance.
- Pipe temperatures are commanded and zero-coded: context, not monitored (Q7) → D6 can be confirmed.
- 2020-01-08: the logged Tair/RH are not what the climate computer controlled on for ≈ 3.5 h — a measurement fault with
  unknown cause (measuring box or logging). HumDef is a free, exact cross-check of the measuring box: it agrees to
  rounding everywhere else, so the rule has no false positives in 5 of 6 compartments.
- CO₂ spikes are dosing plumes (sign, timing, co-occurrence): real but local. D9's "suspect" class stands.

### Negative Results

- **H-p confirmed**, but lamps-off and vent-opening responses are dominated by co-scheduled set-point changes (size and
  sign vary by strategy); event averages cannot isolate physical effects in closed-loop data.
- **H-q confirmed** for sun × lamps; heating/vents/blackout explain variance too but are rejected as regimes on causal grounds.
- **H-r confirmed.**
- **H-s refuted**: the heating set-point did ramp (23 → 27.5 °C), but the logged Tair overshoots it linearly and the
  control actions contradict it — a fault, not a strategy.
- **H-t refuted**: spikes are one-signed and tied to dosing.
- The step-2 rules (univariate spike/range) could not catch Q11; it took a cross-variable consistency check (HumDef).

### Status & Summary

- **Completed.** Takeaway: regimes = sun × lamps; pipes = context; the Reference 2020-01-08 episode is a measurement fault
  now caught by a HumDef consistency rule; CO₂ spikes are dosing plumes.
- Proposed decisions for the user: **D13** (regime definition), **D14** (`humdef_mismatch` rule, already implemented in
  `clean.py`, reversible), confirmation of **D6** (X = {Tair, logit RH, CO2air}).

### Next Steps

1. ~~User decisions on D6, D13, D14~~ → all approved 2026-10-25; `METHODOLOGY.md` §2.1 and §4.5 updated.
2. Step 6 — multivariate structure per regime (condition number, Mardia, Q–Q of D² vs χ²₃); quantify how much the pooled Σ
   mis-states the per-regime Σ.
3. Shared pipeline: `context` builder (sun, lamps, regime, set-points, weather) once D13 is approved.

### References

- `notebooks/00_eda/05_actuator_response.ipynb`
- Related: EXP-2026-10-24-003 (QC rules; Q11 raised), EXP-2026-10-24-004 (regime-conditional bands),
  EXP-2026-10-24-005 (buffer).

---

<a id="exp-2026-10-25-002"></a>
## EXP-2026-10-25-002 — EDA step 6: multivariate structure and Mahalanobis assumptions

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-002
status: completed
tags: [eda, mahalanobis, covariance, normality, calibration, regimes, h2]
```

### Context

H2 claims a single global Mahalanobis model is miscalibrated because normal consists of several regimes, and that
regime-conditioning restores calibration. EDA 05 defined the regimes (D13: sun × lamps) and showed correlations change
sign between them. Notebook: `notebooks/00_eda/06_multivariate.ipynb`. X = {Tair, logit RH, CO2air} (`features.monitored`),
fitted on unflagged training rows of the blocked split, scored on validation + test ("held-out").

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy, scikit-learn (uv.lock)
Code      : notebook only (uses features.context, splits.blocked_split, metrics.rate_with_ci); executed end-to-end with
            jupyter nbconvert --execute --inplace (outputs saved)
```

### Objective

**Goal:** Quantify how far X departs from one-Gaussian assumptions and what that does to held-out false-alarm rates.

**Hypotheses:**
- **H-u** Σ̂ is ill-conditioned enough to matter numerically.
- **H-v** Regime covariances differ substantially from the pooled one.
- **H-w** The global Gaussian D² is miscalibrated on held-out data (rate ≠ α beyond block-bootstrap uncertainty).
- **H-x** Per-regime Gaussian models (μ_r, Σ_r) bring the held-out rate back to nominal.

### Operations

1. Per compartment and regime: cond(correlation matrix), regime-mean shift in pooled D² units, generalised eigenvalues of Σ̂⁻¹Σ̂_r.
2. PCA eigenvalues of the standardised training data.
3. Mardia skewness b₁ (6,000-row subsample, seed 0) and kurtosis b₂, pooled and per regime.
4. Q–Q of D² against χ²₃: global in-sample, global held-out (with/without block 23), per-regime held-out.
5. Rates of D² > χ²₃(1 − α), α = 1 % and 0.1 %, with day- and week-block 95 % bootstrap intervals (B = 2000, seed 0).
6. Global-model held-out alarms by 7-day block, by regime and by controller-clock hour.
7. End of season: daily max `co2_vip` and daytime CO₂ for 12–29 May.
8. Empirical thresholds: validation quantile vs χ²₃, transfer to test, with and without block 23.
9. Classical vs MCD covariance (support 0.9, every 3rd training row, seed 0).

### Results

**Structure.** cond(R) 1.2–9.3. Regime means 0.10–2.02 pooled-D² units from the pooled mean; generalised eigenvalues
0.12–2.10. PCs of standardised X: 45–52 / 26–40 / 8–25 %.

**Normality.** Pooled b₁ 1.6–3.5 (Gaussian 0), b₂ 13.7–18.7 (Gaussian 15). Per regime b₂ up to 26.2 (AICU night);
night 15.6–26.2.

**Rates at α = 1 % (%, week-block 95 % CI).**

| Compartment | global in-sample | global held-out | global w/o block 23 | regime in-sample | regime held-out | regime w/o block 23 |
|-------------|------------------|-----------------|---------------------|------------------|-----------------|---------------------|
| Reference | 0.84 | 0.81 (0.19–1.61) | 0.76 (0.14–1.60) | 1.74 | 1.39 (0.19–3.15) | 1.51 (0.21–3.37) |
| AICU | 1.13 | 1.49 (0.41–2.96) | 0.95 (0.21–1.93) | 2.30 | 2.07 (0.79–3.55) | 2.23 (0.91–3.85) |
| Automatoes | 2.40 | 2.85 (0.13–8.34) | 0.42 (0.07–0.94) | 1.93 | 1.35 (0.22–3.31) | 0.51 (0.17–1.05) |
| Digilog | 3.30 | 4.12 (0.67–10.75) | 1.23 (0.46–2.15) | 1.88 | 3.13 (1.74–4.63) | 3.11 (1.52–4.63) |
| IUACAAS | 0.49 | 1.44 (0.14–3.85) | 0.45 (0.01–1.04) | 1.52 | 2.71 (1.31–5.11) | 1.71 (1.14–2.41) |
| TheAutomators | 1.19 | 0.53 (0.11–1.01) | 0.47 (0.05–1.00) | 2.31 | 2.46 (1.25–3.80) | 2.41 (1.13–3.86) |

**Where alarms fall (global, α = 1 %).** Block 23 (24–29 May, partial validation block) 7.6–36.7 % in AICU, Automatoes,
Digilog, IUACAAS; every other held-out week 0–4 %. Worst two weeks hold 70–95 % of held-out alarms. By regime mostly
"day"; by hour, afternoon (and early morning in Reference/TheAutomators).

**End of season.** `co2_vip` cut in the last 1–2 weeks: Digilog 0 from 16 May, IUACAAS 400 from 16 May and 100 from
25 May, AICU 400 from 22 May, Automatoes 0 from 24 May; Reference (700) and TheAutomators (≈ 905) unchanged. Daytime CO₂
≈ 400–470 ppm on sunny days in the four (600–800 before).

**Empirical thresholds.** 99 % validation quantile with block 23: 10.4–21.7 (χ²₃ 11.34) → test 0.00–0.53 %; without:
9.2–12.5 → test 0.31–1.71 %; at χ²₃: test 0.14–1.09 %. 99.9 % validation quantile without block 23: 13.6–23.8 (χ²₃ 16.27).

**MCD.** det(Σ̂)/det(Σ̂_MCD) 0.95–2.06; Digilog Tair variance ratio 1.70.

### Interpretation

- Regimes are real in location and shape, but within a regime the distribution is a mixture over weeks and hours with
  a narrow core and long tails. A Gaussian threshold calibrated to a narrower Σ_r then over-alarms — the same failure as
  regime-conditional univariate bands (EXP-2026-10-24-004). Conditioning on *means and covariances* alone is not enough;
  the temporal structure (daily profile, slow level; EXP-2026-10-24-005) stays inside each regime.
- On the blocked split the global model's held-out calibration is mostly acceptable; its apparent failure is concentrated
  in one end-of-season week where four teams stopped CO₂ enrichment. That week is a real strategy change that occurs only
  in the last, partial validation block — it violates the assumption behind D10 that every strategy appears in every set.
- Empirical thresholds from ≈ 5 validation weeks are unstable in the far tail; the analytical χ²₃ threshold does no worse.
- With p = 3 and no dominant component, PCA-MSPC's SPE will rest on the third PC (8–25 % of variance).

### Negative Results

- **H-u refuted**: no numerical issue (cond(R) ≤ 9.3).
- **H-v confirmed.**
- **H-w largely refuted on the blocked split** once the wind-down week is set aside (5 of 6 intervals contain 1 %;
  Automatoes is *below* nominal). In-sample, the global tail is heavier than χ²₃ (up to 3.3 % in Digilog).
- **H-x refuted**: per-regime Gaussian models are *worse* (1.4–3.1 % held-out; significantly above 1 % in 3 of 6 even
  without block 23). The second half of H2, as stated for Gaussian regime models, is not supported; residual-based scoring
  (branch 06) remains the candidate.

### Status & Summary

- **Completed.** Takeaway: regime-conditioning does not fix Gaussian calibration (heavier within-regime tails); the global
  model's held-out excess comes mainly from an end-of-season CO₂ wind-down that only the last validation block contains.
- Proposed decision for the user: **D15** — how the protocol treats the wind-down (see `PROGRESS.md`).

### Next Steps

1. ~~User decision on D15~~ → option (a) approved 2026-10-25: keep block 23 in validation, report calibration also without
   it (`splits.wind_down_mask`). Correction: block 23 starts 2020-05-24 23:00 UTC, so training ends on 23 May (24 May is
   buffer) — fixed in the notebook text; no number in this entry changes.
2. EDA step 7 — physics features (VPD, dew point); risk-window thresholds must be sourced from literature.
3. Branch 05 should test regime models with heavier-tailed or empirical thresholds, and in combination with residuals.

### References

- `notebooks/00_eda/06_multivariate.ipynb`
- Related: EXP-2026-10-24-004 (regime-conditional bands), EXP-2026-10-24-005 (block-bootstrap CIs),
  EXP-2026-10-25-001 (regimes, D13).

---

<a id="exp-2026-10-25-003"></a>
## EXP-2026-10-25-003 — EDA step 7: physics features and disease-risk windows

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-003
status: completed
tags: [eda, psychrometrics, vpd, dew-point, h4, literature]
```

### Context

H4 (exploratory) asks whether alarms overlap physics-based disease-risk windows. CLAUDE.md forbids invented domain
thresholds, so risk windows need literature-sourced limits. Notebook: `notebooks/00_eda/07_physics_features.ipynb`;
new shared module `src/greenhouse_ad/physics.py` (VPD, dew point, absolute humidity, humidity deficit, `humid_runs`);
`clean.py` now imports `humidity_deficit` from it (no behaviour change; tests 27 pass).

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4
Code      : notebook + physics.py; executed end-to-end with jupyter nbconvert --execute --inplace (outputs saved)
Literature: web search, Crossref, Consensus; two open-access first pages downloaded (Universidade de Évora repository)
```

### Objective

**Goal:** Derive psychrometric features, decide whether they belong in X, and define H4 risk windows from sourced thresholds.

**Hypotheses:**
- **H-y** Physics features add information beyond (Tair, Rhair) to the monitored vector.
- **H-z** Sustained high humidity (the sourced RH > 90 % condition) is rare in a heated, actively controlled glasshouse.

### Operations

1. Literature: searched for Botrytis/grey-mould humidity, duration and VPD thresholds for greenhouse tomato; verified
   each candidate against an accessible primary text or abstract.
2. Logged HumDef vs `physics.humidity_deficit`; VPD vs VPD converted from HumDef; Spearman ρ(VPD, logit RH), ρ(dew-point margin, RH).
3. Quantiles of RH, VPD, dew-point margin; share of rows with RH > 90 % by regime and month.
4. `humid_runs(RH > 90 %, D)` for D = 1, 2, 4, 6 h (flagged or missing rows break a run): windows, hours, median and
   longest length, share of days with a window; share of time in windows by split set.

### Results

**Literature (verified first-hand).** RH > 90 % as the grey-mould risk condition (Baptista et al. 2011 *Acta Hort.* 893;
2012 *Crop Prot.* 32:144–149, abstracts; their duration classes not accessible). NC State Extension (Quesada-Ocampo 2018,
rev. 2023): 4–6 h of free water suffices for infection; keep RH < 90 %. O'Neill et al. 1997 (*Plant Dis.* 81:36–40):
VPD < 0.2 kPa was a treatment that did not raise infection incidence. Prenger & Ling (OSU AEX-800) VPD limits 0.2 / 0.43 kPa:
secondary citations only — not used (TODO).

**Consistency.** max |HumDef logged − computed| 0.071–0.078 g/m³ (unflagged rows); max |VPD − VPD(HumDef)| 0.010–0.011 kPa;
Spearman ρ(VPD, logit RH) −0.91 … −0.98; ρ(dew-point margin, RH) ≤ −0.998.

**Humidity.** RH > 90 % in 12.1–29.9 % of rows; 82.9–96.4 % of those at night; every month Jan–May. RH p99 93.6–96.6 %.

**Windows (RH > 90 % ≥ D).**

| D | windows per compartment | % of time | days with a window |
|---|-------------------------|-----------|--------------------|
| 1 h | 115–268 | 9.3–27.0 | 47–84 % |
| 2 h | 60–172 | 7.3–25.0 | 31–78 % |
| 4 h | 34–124 | 5.5–21.7 | 20–69 % |
| 6 h | 15–76 | 3.1–15.6 | 9–44 % |

Share of time in 4-h windows by set: train 4.7–20.0 %, val 7.0–21.9 %, test 6.8–26.7 %.

### Interpretation

- Physics features are deterministic transforms of (Tair, Rhair): useful to translate alarms into grower units and to
  define windows, useless as extra monitored variables (Σ̂ would become near-singular without new signal).
- Only the RH limit is sourced. The duration is not: 4 h is borrowed from the free-water infection period as a proxy,
  which RH > 90 % does not guarantee. It must be reported with its 1–6 h sensitivity.
- High humidity is part of normal night operation here, so a detector fitted on these data learns it as normal.
  H4 can at most show that detectors flag *unusual* humid episodes; there are no disease labels to validate risk.

### Negative Results

- **H-y refuted**: no new information beyond (Tair, Rhair).
- **H-z refuted**: RH > 90 % is common (up to 30 % of rows; windows ≥ 4 h on 20–69 % of days).
- Three of four candidate threshold sources could not be used as risk thresholds (duration classes inaccessible; a VPD
  treatment that did not raise infection; VPD limits only from secondary citations).

### Status & Summary

- **Completed.** Takeaway: X unchanged; physics features for interpretation and H4; risk window = RH > 90 % for ≥ 4 h
  (proposed **D16**, duration a labelled assumption with 1–6 h sensitivity).

### Next Steps

1. ~~User decision on D16~~ → approved 2026-10-25; constants and `risk_windows` added to `physics.py`.
2. TODO (literature): obtain Baptista et al. 2012 full text (duration classes) and the Prenger & Ling fact sheet (VPD limits).
3. EDA step 8 — compartment comparison (pooled vs per compartment; Q5, Q10, Q13).

### References

- `notebooks/00_eda/07_physics_features.ipynb`, `src/greenhouse_ad/physics.py`
- Baptista F.J., Bailey B.J., Meneses J.F. (2011). Development of a warning system for controlling *Botrytis cinerea* in
  unheated tomato greenhouses. *Acta Horticulturae* 893:1263–1269. https://rdpc.uevora.pt/bitstream/10174/2825/1/actahort_893_b.pdf
- Baptista F.J., Bailey B.J., Meneses J.F. (2012). Effect of nocturnal ventilation on the occurrence of *Botrytis cinerea* in
  Mediterranean unheated tomato greenhouses. *Crop Protection* 32:144–149. https://rdpc.uevora.pt/bitstream/10174/2901/1/JCRP_2012.pdf
- Quesada-Ocampo L. (2018, rev. 2023). Botrytis gray mold of tomato. NC State Extension. https://content.ces.ncsu.edu/botrytis-gray-mold-of-tomato
- O'Neill T.M., Shtienberg D., Elad Y. (1997). Effect of some host and microclimate factors on infection of tomato stems by
  *Botrytis cinerea*. *Plant Disease* 81:36–40. https://doi.org/10.1094/PDIS.1997.81.1.36
- Related: EXP-2026-10-25-001 (HumDef consistency, `humdef_mismatch`).

---

<a id="exp-2026-10-25-004"></a>
## EXP-2026-10-25-004 — EDA step 8: compartment comparison, pooled vs per-compartment, start-up phase

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-004
status: completed
tags: [eda, compartments, pooling, transfer, start-up, calibration, sensitivity]
```

### Context

Last EDA step. Open questions: Q5 (per-compartment or pooled "normal"?), Q10 (can the grower-run Reference compartment
define "normal"?), Q13 (exclude the start-up phase 16–30 Dec from fitting?). Notebook: `notebooks/00_eda/08_compartments.ipynb`.
Yardstick: global Gaussian Mahalanobis on X = {Tair, logit RH, CO2air} (EDA 06), fitted on unflagged training rows of the
blocked split; rates of D² > χ²₃(0.99) on held-out rows, with and without the wind-down block (D15).

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy (uv.lock)
Code      : notebook only; executed end-to-end with jupyter nbconvert --execute --inplace (outputs saved)
```

### Objective

**Goal:** Decide the unit of modelling (compartment vs pooled) and the treatment of the start-up phase.

**Hypotheses:**
- **H-aa** Compartments share one "normal": a model fitted on one compartment is calibrated on another.
- **H-ab** A pooled model is as good as per-compartment models (calibrated without loss of sensitivity).
- **H-ac** Including the start-up weeks in fitting degrades held-out calibration.

### Operations

1. Training means, standard deviations and correlations per compartment; 7-day means of X over the season.
2. Transfer matrix: model fitted on A, false-alarm rate on B's held-out rows (6 × 6), with and without the wind-down block.
3. Pooled (6 compartments), pooled AI (5) and shape-pooled (own mean and sd, pooled correlation) models per compartment:
   rate with week-block 95 % CI; generalised eigenvalues λ of Σ_model⁻¹Σ_own; worst-direction detection shift 1/√λ_min.
4. Start-up = before 2019-12-30 23:00 UTC (Q13: 16–30 Dec): daily means of the first five weeks; exceedance of start-up
   rows under a model fitted without them; held-out and January rates with vs without start-up in fitting; λ range.

### Results

**Differences.** Mean CO₂ 599–757 ppm, CO₂ sd 115–187 ppm, Tair sd 3.0–4.7 °C; ρ(T, RH) −0.22 … −0.54;
ρ(T, CO₂) −0.25 (Digilog) … +0.26 (Automatoes).

**Transfer (α = 1 %, without wind-down).** Own model 0.42–1.23 %; foreign models 0.07–28.4 % (median per target 0.35–4.81 %).
Reference model on AI compartments 0.07–10.79 %; AI models on Reference 0.77–13.63 %.

**Pooling (without wind-down).**

| Variant | rate % | worst-direction shift 1/√λ_min |
|---------|--------|--------------------------------|
| own | 0.42–1.23 | 1.00 |
| pooled | 0.09–1.80 | 1.15–1.67 |
| pooled AI | 0.15–1.61 | 1.18–1.64 |
| shape-pooled | 0.24–0.90 | 1.06–1.45 |

**Start-up.** 15.6 % of training rows. Under a model without them, 1.7–29.7 % of start-up rows exceed the threshold.
Held-out rate with / without start-up in fitting: 0.42–1.23 % / 0.38–1.55 % (per compartment −0.09 … +0.94 pp:
up in 3, down in 2, unchanged in 1); λ(Σ_without⁻¹Σ_with) up to 1.18–1.85. 16–19 Dec nearly identical in all compartments; RH keeps
rising into the second week of January.

### Interpretation

- Each control strategy produces its own "normal": a borrowed model is either flooded with alarms or blind. The grower
  compartment is not a reference distribution for the AI compartments.
- Pooling hides this as apparent calibration: a wider Σ̂ alarms at about the right rate on clean data but needs larger
  faults to fire (up to 1.67× in the worst direction). Calibration must always be read together with sensitivity.
- The start-up weeks are an atypical, training-only period (blocks 0–1); fitting on them widens Σ̂ without helping any
  held-out week. The boundary is soft (a ramp into January); 30 Dec removes the most atypical part.

### Negative Results

- **H-aa refuted** (0.07–28 % instead of ≈ 1 %).
- **H-ab refuted**: pooled models trade sensitivity for apparent calibration.
- **H-ac refuted as stated**: including start-up does not degrade held-out calibration (excluding it moves rates by at most
  +0.94 pp, towards nominal for Automatoes); its cost is sensitivity (wider Σ̂), not calibration.

### Status & Summary

- **Completed — EDA phase complete (8/8).** Proposed: **D17** per-compartment models (pool only at the metric level;
  transfer stays a robustness study), **D18** exclude 16–30 Dec from fitting (fit mask only; rows kept).

### Next Steps

1. ~~User decisions on D17, D18~~ → approved 2026-10-25; D18 implemented in `features.fit_mask` (this entry used the
   pre-D18 mask, reproducible with `exclude_start_up=False`).
2. Finish the shared pipeline (detector protocol, injection I1–I5, detection metrics), freeze §2 and tag `protocol-v1`.

### References

- `notebooks/00_eda/08_compartments.ipynb`
- Related: EXP-2026-10-25-002 (global model calibration, wind-down), EXP-2026-10-24-004 (start-up phase noted, Q13).

---

<a id="exp-2026-10-25-005"></a>
## EXP-2026-10-25-005 — Protocol check: anomaly injection on the real test data

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-005
status: completed
tags: [protocol, injection, detection-metrics, h1, null-control]
```

### Context

Before tagging `protocol-v1`, the shared pipeline got its last pieces: the `Detector` protocol
(`src/greenhouse_ad/detectors/base.py`), detection metrics in `metrics.py` (alarm runs, false alarms per day, event detection
with a 1-h tolerance, PR-AUC, attribution) and `src/greenhouse_ad/injection.py` (I1–I5, `METHODOLOGY.md` §2.3). This check
asks whether the injections behave as the taxonomy promises on the real data and whether the magnitudes discriminate.
Notebook: `notebooks/00_protocol/01_injection_check.ipynb`. Not a method result: the two detectors are reference
implementations defined only in the notebook.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scikit-learn (uv.lock)
Code      : injection.py, metrics.py, detectors/base.py + tests (36 pass); notebook executed with jupyter nbconvert
Seeds     : injection.copy_seed(compartment, kind, magnitude) from SEED = 0
```

### Objective

**Goal:** Validate placement, construction and difficulty range of I1–I5 before freezing them.

**Hypotheses:**
- **H-ad** Every type can place ≈ 20 events per compartment in the test blocks.
- **H-ae** For each type, recall of simple reference detectors rises from near the null control to near 1 across the
  magnitude grid (the grid discriminates).
- **H-af** I2 and I5 preserve the marginals (injected values outside the training 99 % band at the clean rate).

### Operations

1. Per compartment (D17): reference detectors fitted on D18 fit-mask training rows — univariate Gaussian bands (Bonferroni α/3)
   and global Mahalanobis (contributions z_j·(Σ⁻¹z)_j), α = 1 %.
2. One injected test copy per compartment × type × magnitude (17 copies × 6 compartments); event recall, null recall (same
   windows on clean data), median delay, top-1 attribution; realised sizes; share of injected values outside the 99 % band.
3. First version of I2 (magnitude = segment length 1/3/6 h, donors ±7 days, minimum break 0.5σ) → redesign (below) → rerun.

### Results

**Placement.** 20 events per copy for I1, I2 (2σ: 16–20), I3; I4 11–16; I5 7–20 (3-h: 7–8 in four compartments).

**Recall (mean over compartments) vs null.**

| Type | magnitude grid | univariate | Mahalanobis | null |
|------|----------------|------------|-------------|------|
| I1 | k = 2/3/4/6 σ | 0.16/0.64/0.88/1.00 | 0.23/0.80/0.93/1.00 | 0.00–0.04 |
| I2 v1 | 1/3/6 h (size ≈ 0.64σ) | 0.04/0.06/0.08 | 0.03/0.07/0.12 | 0.02–0.08 |
| I2 v2 | min break 0.5/1/1.5/2 σ | 0.09/0.20/0.16/0.33 | 0.10/0.27/0.32/0.60 | 0.08–0.12 |
| I3 | 1/3/6/12 h | 0.05/0.02/0.08/0.12 | 0.05/0.03/0.08/0.22 | 0.02–0.15 |
| I4 | k = 1/2/3/4 σ over 24 h | 0.23/0.39/0.88/1.00 | 0.29/0.59/0.96/1.00 | 0.20–0.27 |
| I5 | 1/3 h | 0.11/0.22 | 0.07/0.15 | 0.09–0.21 |

I1 top-1 attribution 0.95–1.00. I2 v2 realised size medians 0.65/1.29/1.74/2.13 σ; injected rows outside the training 99 % band
0.3/4.9/12.6/17.2 % (clean test rows 0.2–1.9 %); I5 0.5–1.4 %.

### Interpretation

- I1 and I4 grids span hard → easy; I3 and I5 are invisible to single-step, context-free detectors — which is what makes them
  useful for the dynamic and regime-conditional branches.
- The first I2 could not test H1: copies from the same clock time a few days away are too similar (≈ 0.6σ), so even a
  multivariate model stayed at chance. Defining the magnitude as the minimum break restores a discriminating grid, and the
  multivariate–univariate gap grows with it (0.60 vs 0.33 at 2σ).
- There is a real tension in I2: a large break in one variable within the same regime partly leaves that variable's normal
  range (up to 17 % of rows). The univariate baseline catches those rows for that reason; the out-of-band share must be
  reported with every I2 result.
- Long event windows collect chance alarms (null 15–27 %); recall without its null control would overstate detection.

### Negative Results

- **H-ad** holds for I1–I3; refuted for I4 (11–16) and partly I5 (7–20).
- **H-ae refuted for I2 v1** → redesign; holds for I1, I4, I2 v2; not applicable as stated to I3/I5 (by design invisible
  to these reference detectors).
- **H-af** holds for I5 and small I2 breaks; refuted for I2 ≥ 1σ (4.9–17.2 % outside the band).
- `metrics.event_detection` lost the time zone when nothing was detected — found here, fixed, regression test added.

### Status & Summary

- **Completed.** Injection parameters proposed as **D19** (`PROGRESS.md`); after approval, `METHODOLOGY.md` §2.3–2.4 are
  updated, §2 is frozen and `protocol-v1` is tagged.

### Next Steps

1. ~~User decision on D19~~ → approved 2026-10-25.
2. ~~Freeze `METHODOLOGY.md` §2; tag `protocol-v1`~~ → done 2026-10-25; method branches next.

### References

- `notebooks/00_protocol/01_injection_check.ipynb`, `src/greenhouse_ad/injection.py`, `src/greenhouse_ad/metrics.py`,
  `src/greenhouse_ad/detectors/base.py`
- Related: EXP-2026-10-25-002 (global Mahalanobis, calibration), EXP-2026-10-24-004 (univariate bands).

---

<a id="exp-2026-10-25-006"></a>
## EXP-2026-10-25-006 — Method 01: univariate bands (baseline for H1)

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-006
status: completed
protocol: protocol-v1
branch: method/01-univariate-baseline (commit c753b2c)
tags: [method-01, univariate, baseline, h1, calibration]
```

### Context

First method under the frozen protocol. Per-variable bands with Bonferroni α/3 (`METHODOLOGY.md` §4.1), evaluated with the
shared harness `greenhouse_ad.evaluate` (calibration, real faults, D19 injections with null control). Full results:
`reports/univariate-baseline/RESULTS.md` on the branch; notebook `notebooks/01_univariate-baseline/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy (uv.lock)
Seeds     : injection copy_seed base 0; bootstrap seed 0
```

### Objective

**Goal:** Establish the reference point for H1 and the calibration baseline.

**Hypotheses:**
- **H-ag** Global Gaussian bands with Bonferroni α/3 are calibrated on clean test data (rate ≤ α within block-bootstrap CIs).
- **H-ah** (§4.1 expectation) Bands catch I1 and miss I2 and I5.
- **H-ai** Regime-conditional bands improve detection without losing calibration.

### Operations

Four variants — G (global Gaussian, **primary, declared before evaluation**), Q (global quantile), G|r, Q|r (per D13 regime) —
each run through `evaluate_all` over the six compartments: α = 1 % and 0.1 %; 17 injected copies per compartment; I2 events
split by whether injected values leave the training 99 % band.

### Results

- **Calibration (α = 1 %, test):** G 0.45–0.88 % (mean 0.62 %), all week-block CIs contain 1 %, ≈ 0.8 false alarms/day;
  Q 0.17–2.70 %; G|r mean 2.68 %, Q|r 2.97 %. Validation with the wind-down block: G mean 3.2 % (Automatoes 6.5 %, Digilog 7.6 %);
  without: 1.14 %. α = 0.1 %: G test 0.00–0.35 %.
- **Real faults:** G/Q 6/7 (miss: one-row HumDef mismatch 2019-12-16 11:05); regime variants 7/7.
- **Injection, G (recall vs null):** I1 0.16/0.64/0.88/1.00 (≤ 0.04); I2 0.09/0.20/0.16/0.33 (0.08–0.11); I3 ≈ null; I4
  0.23/0.38/0.88/1.00 (≈ 0.22); I5 ≈ null. I2 inside the 99 % band: 0.05–0.10 vs null 0.09–0.13; leaving it: 0.33–0.62.
- **Regime variants:** I5 PR-AUC 0.24–0.37 (G 0.04–0.07); I1 2σ recall 0.63 (G 0.16).

### Interpretation

- The primary baseline is honest: calibrated, cheap, and white-box. What it detects of correlation breaks it detects only
  through out-of-range values — the H1 contrast branch 02 must beat.
- Regime context carries real information (I5), but Gaussian/quantile bands per regime are ≈ 3× over nominal — the third time
  this failure appears (EDA 03, EDA 06). Branch 05 has to solve calibration, not only sensitivity.

### Negative Results

- **H-ag confirmed** for G (and Q at the mean, with IUACAAS at 2.7 %).
- **H-ah confirmed**, with the refinement that large I2 breaks are partly caught via out-of-band values.
- **H-ai refuted:** regime bands gain sensitivity only at ≈ 3× the false-alarm rate.

### Status & Summary

- **Completed.** Baseline for H1 established; branch `method/01-univariate-baseline` ready for review/merge (D5).

### Next Steps

1. Review and merge `method/01` into `main` (pull request, D5) — on user request.
2. `method/02-mahalanobis`: same harness; key test = I2 inside the band at calibrated α.

### References

- Branch `method/01-univariate-baseline`: `reports/univariate-baseline/RESULTS.md`, `notebooks/01_univariate-baseline/01_evaluation.ipynb`
- Related: EXP-2026-10-24-004 (univariate bands in EDA), EXP-2026-10-25-005 (injection check).

---

<a id="exp-2026-10-25-007"></a>
## EXP-2026-10-25-007 — Method 02: global Mahalanobis distance (multivariate contrast for H1)

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-007
status: completed
protocol: protocol-v1
branch: method/02-mahalanobis (commit 84e3186; merged into main via PR #2, 5f38ed7)
tags: [method-02, mahalanobis, h1, h2, calibration, attribution]
```

### Context

Second method under the frozen protocol (`METHODOLOGY.md` §4.2), evaluated with `greenhouse_ad.evaluate` exactly like method 01
(EXP-2026-10-25-006), whose primary variant G was re-run on the same seeded injections for a paired comparison. Full results:
`reports/mahalanobis/RESULTS.md`; notebook `notebooks/02_mahalanobis/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1
Seeds     : injection copy_seed base 0; bootstrap seed 0 (rate CIs and the paired in-band I2 bootstrap over events)
```

### Objective

**Goal:** Test whether a global multivariate model detects correlation breaks that univariate bands miss (H1), and whether it is
miscalibrated on greenhouse data (H2).

**Hypotheses:**
- **H-aj** (H1) On I2 events whose injected values stay inside the training 99 % bands, M's recall exceeds both its null and G's
  recall (paired, 95 % CI excluding 0).
- **H-ak** (H2) The global model with the analytical threshold is miscalibrated on clean test data (rate outside the week-block CI
  around α in at least some compartments).
- **H-al** Empirical validation thresholds calibrate better than the analytical one.

### Operations

`Mahalanobis` detector: classical μ̂, Σ̂ per compartment on the D18 fit mask; score D². Variants — **M** (finite-sample F threshold,
RBC contributions; **primary, declared before evaluation**), M-val (validation (1 − α) quantile via the `calibrate` hook),
M-white / M-part (ZCA-whitened and partial contributions; attribution only, run on I1/I2/I4). Each run through `evaluate_all` over
the six compartments, α = 1 % and 0.1 %. Checks: cond(R), Mardia b₂, Q–Q of D² vs χ²₃ (train and test), M-val threshold ratios
with and without the wind-down block. I2 events split by `outside_99_band`; paired M vs G on in-band events, 2000 bootstrap
resamples of events.

### Results

- **Assumptions:** cond(R) 2.6–7.9; Mardia b₂ 14.2–18.4 (Gaussian 15); F threshold = χ²₃ to 3 decimals (n ≈ 23,000). Training D²
  upper tail 0.98–1.32× χ²₃ (99 %), 1.09–1.33× (99.9 %); **test D² below χ²₃ over the whole body in all six compartments**
  (99 % quantile 0.64–1.05×).
- **Calibration (α = 1 %, test):** M 0.29–1.07 % (mean 0.51 %), all week-block CIs contain 1 %, ≈ 0.6 false alarms/day
  (G 0.62 %, ≈ 0.8/day). Validation with wind-down mean 3.41 %, without 1.33 %. α = 0.1 %: test 0.00–0.42 % (mean 0.12 %).
  M-val: validation thresholds up to 2.5× the analytical one (Automatoes 2.0–2.5×, IUACAAS 1.9–2.0×, Digilog 1.4–1.5×; without
  the wind-down block 0.82–1.23×) → test 0.00–0.36 % (mean 0.19 %).
- **Real faults:** 6/7 for M and M-val, the same events as G.
- **Injection, M (recall vs null; G in brackets):** I1 0.23/0.80/0.93/1.00 (G 0.16/0.64/0.88/1.00; null ≤ 0.04);
  I2 0.10/0.28/0.33/0.60 (G 0.09/0.20/0.16/0.33; null 0.07–0.11); I3 ≈ null except 12 h 0.22 vs 0.15; I4 0.29/0.59/0.96/1.00
  (G 0.23/0.38/0.88/1.00; null ≈ 0.22–0.28; median delay 11–17 h); I5 ≈ null. PR-AUC above G for I1, I2, I4 at every magnitude.
- **In-band I2 (355 events):** M 0.19 (0.15–0.23), G 0.08 (0.05–0.11), null 0.10 (0.07–0.14); paired M − G +0.11 (0.08–0.15),
  M − null +0.09 (0.05–0.13); 42 vs 2 discordant events. By magnitude M 0.10/0.17/0.20/0.39.
- **Attribution top-1** (detected single-variable events): RBC 0.856 (734 events), whitened 0.847, partial 0.856; G 0.899 (612).

### Interpretation

- The multivariate model does what bands cannot — it sees correlation breaks inside the marginal range — but weakly: a single
  global Σ̂ spans day/night, lamp regimes and all training weeks, so its ellipsoid is wide (test D² below χ²₃) and only breaks
  ≥ 1.5σ stand out. The same width makes it conservative rather than miscalibrated.
- The H2 mechanism expected in `PROJECT.md` (regimes, autocorrelation) does not show on test under the blocked split; the one
  real calibration failure is temporal (end-of-season strategy change, D15), and it is what breaks empirical thresholds.
- The explanation method is not a lever at p = 3: three decompositions give the same top-1 accuracy within 0.01.

### Negative Results

- **H-aj confirmed**, with a small effect (+0.11 recall over G; in-band recall < 0.4 even at 2σ).
- **H-ak refuted** for the global model under the blocked split (all test CIs contain 1 %; rates are at or below nominal).
- **H-al refuted:** validation thresholds are inflated by the wind-down block and over-conservative on test.

### Status & Summary

- **Completed and merged** into `main` (PR #2, branch kept). Primary M: calibrated (conservative), H1 supported with a small
  effect, H2 not supported for the global model.

### Next Steps

1. `method/03-robust-mcd`: merge `main` into the branch; test whether a robust Σ̂ narrows the ellipsoid and raises in-band I2
   recall at calibrated α.
2. Methods 05/06: narrow Σ̂ by conditioning on regime or context without the ≈ 3× false-alarm rate of regime bands.

### References

- Branch `method/02-mahalanobis`: `reports/mahalanobis/RESULTS.md`, `notebooks/02_mahalanobis/01_evaluation.ipynb`
- Alcalá, C. F. & Qin, S. J. (2009). Reconstruction-based contribution for process monitoring. *Automatica* 45(7), 1593–1600.
- Related: EXP-2026-10-25-002 (Mahalanobis assumptions in EDA), EXP-2026-10-25-006 (method 01).

---

<a id="exp-2026-10-25-008"></a>
## EXP-2026-10-25-008 — Method 03: robust Mahalanobis distance (MCD)

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-008
status: completed
protocol: protocol-v1
branch: method/03-robust-mcd (commit d687725; merged into main via PR #3, 412c82e)
tags: [method-03, mcd, robust, h1, h2, calibration, negative-result]
```

### Context

Third method under the frozen protocol (`METHODOLOGY.md` §4.3). Method 02 (EXP-2026-10-25-007) found the classical Σ̂ wider than
the test weeks need (test D² below χ²₃) and only a small in-band I2 gain over the univariate baseline. §4.3 asks how much past
unlabelled anomalies inflate the classical Σ̂. Full results: `reports/robust-mcd/RESULTS.md`; notebook
`notebooks/03_robust-mcd/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · scikit-learn 1.9.1
Seeds     : injection copy_seed base 0; bootstrap seed 0; FastMCD random_state 0
```

### Objective

**Goal:** Measure how much the classical Σ̂ is inflated by unlabelled anomalies, and whether a robust Σ̂ restores sensitivity at
calibrated α.

**Hypotheses:**
- **H-am** The rows down-weighted by the MCD are scattered (anomalies), not concentrated in a regime, clock hour or season.
- **H-an** The primary robust model (R75) is calibrated on clean test data (rate within the week-block CI around α).
- **H-ao** R75 detects more in-band I2 breaks than M beyond its own null (paired excess > 0).

### Operations

`RobustMCD` (subclass of method 02's `Mahalanobis`): μ̂, Σ̂ from `sklearn.covariance.MinCovDet` (FastMCD → Croux–Haesbroeck
consistency correction → reweighting at χ²₃(0.975) → corrected again; verified in the unit tests), score D², RBC contributions,
χ²₃ threshold. Variants **R75** (h = 0.75 n, **primary, declared before evaluation**) and R50 (h = (n + p + 1)/2). M (method 02)
and G (method 01) re-run on the same seeded injections. Diagnostics: share of rows kept by the reweighting, by regime, controller
clock hour and 7-day training block; generalised eigenvalues and determinant ratio of Σ̂_MCD vs Σ̂_classical; Q–Q of D² vs χ²₃.
Paired in-band I2 comparison (2000 bootstrap resamples of events).

### Results

- **Down-weighted rows:** R75 drops 10–16 % of training rows (2.5 % expected at a clean Gaussian): 21–56 % of day-regime rows,
  ≤ 7 % of night rows (night+lamps ≤ 14 %), mostly at controller-clock hours 11–19 (up to 42 %) and in spring training blocks
  15–22 (up to 69 % in block 22). Automatoes block 5 (2020-01-19 23:00 → 01-26 23:00 UTC) loses 51 %.
- **Σ̂ narrower:** determinant ratio R75 0.23–0.69, R50 0.13–0.36; smallest generalised eigenvalue 0.30–0.74 (R75).
- **Calibration (α = 1 %, test):** R75 0.57–5.59 % (mean 2.52 %; above 1 % in five of six; only Digilog's wide week-block CI
  excludes 1 %), ≈ 2.2 false alarms/day; R50 1.2–16.9 % (mean 9.2 %); M 0.51 %. Validation R75 mean 10.7 % (5.1 % without the
  wind-down block). Q–Q: R75 training D² 1.26–4.57× χ²₃ at 99 %, test 0.90–1.53×.
- **Real faults:** 6/7 for all variants.
- **Injection:** raw recall above M (I1 2σ 0.37 vs 0.23; I2 2σ 0.75 vs 0.60) but the null rises with it; excess over null I2
  0.02/0.18/0.29/0.48 (M 0.03/0.18/0.24/0.48), I4 3–4σ 0.50/0.56 (M 0.69/0.78). PR-AUC R75 within ±0.04 of M; R50 lower.
- **In-band I2 (355 events):** R75 recall 0.37 (0.32–0.42), excess 0.12 (0.07–0.17); M 0.19, excess 0.09 (0.05–0.12); paired
  excess R75 − M +0.03 (−0.01–0.07).
- **Attribution top-1:** R75 0.81 (889 events), R50 0.71 (1000), M 0.86, G 0.90.

### Interpretation

- The classical Σ̂ is wide because "normal" is a mixture of operating states (night/day, winter/spring), not because of
  contamination. The MCD's support mask is a map of that structure: it rejects sunny spring days.
- This is the H2 mechanism appearing in a different form: a single elliptical model cannot represent several regimes — the
  classical estimate absorbs them into a wide, conservative ellipsoid (method 02); the robust estimate keeps one core and
  mislabels the rest (this experiment).

### Negative Results

- **H-am refuted:** the down-weighted rows are structured (day regime, midday, spring), not scattered anomalies.
- **H-an refuted:** R75 alarms 2.5× nominal on test; R50 9×.
- **H-ao refuted:** no excess-recall gain over M (+0.03, CI includes 0); higher raw recall is matched by chance alarms.

### Status & Summary

- **Completed and merged** into `main` (PR #3, branch kept). Robust estimation is not a fix for the global model; the classical
  M (method 02) remains the reference global model.

### Next Steps

1. `method/04-pca-mspc`: merge `main` into the branch; keep the classical covariance; test whether SPE isolates correlation breaks.
2. Methods 05/06 must model the day/season structure the MCD exposed.
3. Check the Automatoes week 2020-01-19 → 01-26 against QC flags and the strategy log (candidate atypical week).

### References

- Branch `method/03-robust-mcd`: `reports/robust-mcd/RESULTS.md`, `notebooks/03_robust-mcd/01_evaluation.ipynb`
- Rousseeuw, P. J. (1984). Least median of squares regression. *JASA* 79(388), 871–880.
- Rousseeuw, P. J. & Van Driessen, K. (1999). A fast algorithm for the minimum covariance determinant estimator. *Technometrics* 41(3), 212–223.
- Croux, C. & Haesbroeck, G. (1999). Influence function and efficiency of the MCD scatter matrix estimator. *J. Multivariate Analysis* 71(2), 161–190.
- Related: EXP-2026-10-25-002 (EDA 06), EXP-2026-10-25-007 (method 02).

---

<a id="exp-2026-10-25-009"></a>
## EXP-2026-10-25-009 — Training-data check: Automatoes week rejected by the MCD

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-009
status: completed
protocol: protocol-v1
branch: main
tags: [data-check, automatoes, co2, strategy, fit-mask]
```

### Context

Method 03 (EXP-2026-10-25-008) found that the reweighted MCD drops 51 % of the Automatoes training rows in block 5
(2020-01-19 23:00 → 01-26 23:00 UTC), against ≤ 14 % in every other winter block. A fault missed by the QC rules would contaminate
fitting and be missing from the real-fault test set (D7, D9), so the week was checked before starting method 04. Notebook:
`notebooks/00_protocol/02_automatoes_co2_week.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · scikit-learn 1.9.1
Seeds     : FastMCD random_state 0; bootstrap seed 0
```

### Objective

**Goal:** Decide whether the rejected rows are a measurement fault or real operation, and whether they should stay in fitting.

**Hypotheses:**
- **H-ap** The rejected rows are a sensor/logging fault not caught by the QC rules (prediction: CO₂ departs from its set-point,
  or other variables / HumDef disagree, or a QC flag nearby).
- **H-aq** (alternative) They are a deliberate strategy change (prediction: a set-point change explains them, measured values
  track it, other compartments unchanged).

### Operations

QC reasons in the block (`clean.qc_reasons`); R75 and classical M scores and RBC contributions over 2020-01-14 → 02-02 (all rows);
requested (`co2_sp`) and realised (`co2_vip`) CO₂ set-points, dosing, vents and heating set-point per day; CO2air − co2_vip with
vents closed before / during / after; daily CO₂ of all six compartments; classical M refitted without the episode rows
(test and validation-without-wind-down rate at α = 1 %).

### Results

- **QC:** no flag on X in the block (12 `led_nan_artifact` rows on computed lamp PAR only).
- **Strategy log:** `co2_sp` raised from 700 to 1000 ppm, 2020-01-21 12:30 → 01-27 14:05 UTC, 4–17 h/day — the only sustained
  ≥ 1000 ppm period in winter (December: one 6-h day; April–May ≤ 8 h/day). `co2_vip` daily mean 660–718 ppm (before 449–518).
- **Measured CO₂ tracks the set-point:** median CO2air − co2_vip with vents closed 42 ppm during, 42 before, 52 after; hourly
  means 954–1068 ppm during the set-point hours; dosing continues; other compartments unchanged.
- **What the MCD rejects:** CO₂ only (top RBC variable CO₂ in 974 of 982 outlying rows; mean robust z CO₂ +3.1, Tair +0.03,
  logit RH −0.06). Classical M: 1–7 % of rows beyond χ²₃(0.975) per day vs 43–71 % for R75.
- **Effect on fitting (classical M):** episode = 1,747 of 23,282 training rows (7.5 %); without it σ(CO₂) 156 → 138 ppm,
  det Σ̂ × 0.79, test rate at α = 1 % 0.57 → 1.16 % (CI 0.33–2.11 %); validation without wind-down 2.13 → 2.54 %.

### Interpretation

- A one-week CO₂-enrichment trial by the Automatoes team: real, controlled operation, invisible to the QC rules by design (they
  target measurement faults) and correctly ignored by the classical model.
- It is another instance of strategy-driven non-stationarity (like the D15 wind-down): normal operation includes deliberate
  set-point changes. Models conditioned on set-points (branch 06) should absorb it; static models see it as spread.

### Negative Results

- **H-ap refuted:** no fault signature — values track the set-point with the usual offset, no QC flag, no other variable affected.
- **H-aq confirmed.**

### Status & Summary

- **Completed.** The week is a CO₂-enrichment trial, not a fault. Recommendation: keep it in training, no protocol change —
  **D20**, approved 2026-10-25. Recorded in `DATA_DICTIONARY.md` §7 (not flagged).

### Next Steps

1. `method/04-pca-mspc` (D20 approved: no protocol change, methods 01–03 stand).

### References

- `notebooks/00_protocol/02_automatoes_co2_week.ipynb`
- Related: EXP-2026-10-25-008 (method 03), EXP-2026-10-25-002 (EDA 06, D15), EXP-2026-10-24-003 (EDA 02, QC rules).

---

<a id="exp-2026-10-25-010"></a>
## EXP-2026-10-25-010 — Method 04: PCA-MSPC (T² and SPE; test of H3)

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-010
status: completed
protocol: protocol-v1
branch: method/04-pca-mspc (commit 667824a; merged into main via PR #4, 495d7c0)
tags: [method-04, pca, mspc, t2, spe, h3, attribution, negative-result]
```

### Context

Fourth method under the frozen protocol (`METHODOLOGY.md` §4.4), the direct test of H3. Methods 02–03 (EXP-2026-10-25-007/008)
established the classical global Mahalanobis model M as the reference; EDA 06 found no low-dimensional structure in X
(PCs 45–52 / 26–40 / 8–25 %). Full results: `reports/pca-mspc/RESULTS.md`; notebook `notebooks/04_pca-mspc/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · scikit-learn 1.9.1
Seeds     : injection copy_seed base 0; bootstrap seed 0
```

### Objective

**Goal:** Test whether splitting the multivariate score into T² (in-model) and SPE (off-model) separates states and improves
the explanation (H3), without losing detection.

**Hypotheses:**
- **H-ar** (H3a) Correlation breaks (I2) alarm predominantly through SPE, more often than spikes (I1) and drifts (I4).
- **H-as** (H3b) Top-1 attribution of the primary PCA-MSPC is at least that of RBC on D² (M, 0.86).
- **H-at** The primary variant detects in-band I2 breaks at least as well as M (paired excess difference CI including or above 0).

### Operations

`PCAMSPC`: standardisation and PCA on training rows; T² with the finite-sample F limit; SPE with Box's g·χ²_h (Jackson–Mudholkar
for comparison); protocol score max(−log10 p_T², −log10 p_SPE), threshold −log10(α/2); `explain` = RBC of the dominating
statistic. Variants **P\*** (k per compartment by element-wise PRESS on clean validation rows, k ∈ {1, 2}; **primary, declared
before evaluation**) and P2 (k = 2). M and G re-run on the same seeded injections. Per-statistic calibration at α/2; for every
detected injected event the injected copy is rebuilt with the harness seed and the dominating statistic and the T²-/SPE-RBC
top-1 are read at the first alarm. Paired in-band I2 comparison (2000 bootstrap resamples of events).

### Results

- **Structure / k:** eigenvalues 48–57 / 24–37 / 7–21 % of standardised variance; PRESS selects k = 1 in all six compartments (also
  without the wind-down block); in Reference, Automatoes and Digilog PRESS(k = 1) 1.11–1.26 > PRESS(k = 0) 1.06–1.17.
- **Limits:** F limit = χ²_k to 3 decimals; Box vs Jackson–Mudholkar 0.3–4.3 % apart for k = 2, 1–21 % for k = 1.
  P\* T² rate on clean test 0.00 % at α/2 in every compartment.
- **Calibration (α = 1 %, test):** P\* 0.00–0.98 % (mean 0.51 %), P2 0.04–0.81 % (mean 0.48 %), none above nominal; validation
  P\* 2.2 % (M 3.4 %), without wind-down 0.72 %.
- **Real faults:** 6/7 for every variant; at P\*'s first alarm SPE dominates in 4, T² in 2.
- **Injection:** P\* below M on I1, I2, I4 (I1 3σ 0.44 vs 0.80; I2 2σ 0.35 vs 0.60; I4 3σ 0.70 vs 0.96; PR-AUC lower at every
  magnitude); P2 within ±0.07 of M in PR-AUC and excess recall.
- **In-band I2 (355 events):** P\* excess 0.02 (−0.01–0.04), paired vs M −0.07 (−0.10 – −0.04); P2 excess 0.11 (0.07–0.16),
  vs M +0.03 (−0.00–0.06).
- **Dominating statistic (share SPE):** P\* I2 1.00, I1 0.87–1.00, I4 0.87–1.00; P2 I2 0.54–0.66, I1 0.72–0.88, I4 0.58–0.78.
- **Attribution top-1:** P\* 0.75 (542 events; SPE-dominated 0.66–0.89, T²-dominated 0.44); P2 0.29 (705; SPE-dominated 0.05–0.16,
  T²-dominated 0.63–0.98); M 0.86, G 0.90. For k = p − 1 the SPE-RBC of all variables are equal (spread < 10⁻¹¹).

### Interpretation

- At p = 3 without low-dimensional structure, T² and SPE are a re-weighting of the same three directions. The unweighted SPE
  (k = 1: t₂² + t₃²) discards the variance information that makes D² sensitive, and T² on a tail-less PC1 spends α/2 for nothing.
- With one residual direction (k = p − 1) SPE alarms are not attributable at all: reconstructing any single variable removes
  the residual — a structural limit of contribution analysis, not an implementation issue.
- PRESS selects the best predictor of the variables, which is not the best detector.

### Negative Results

- **H-ar refuted:** I2 is no more SPE-dominated than I1/I4 (P2: less).
- **H-as refuted:** 0.75 (P\*) and 0.29 (P2) vs 0.86 for RBC on D².
- **H-at refuted for P\*** (−0.07, CI excludes 0); P2 equals M.
- Overall **H3 is not supported** for these data.

### Status & Summary

- **Completed and merged** into `main` (PR #4, branch kept). M (method 02) remains the reference global model; the static global
  family (methods 02–04) is exhausted.

### Next Steps

1. `method/05-regime-conditional`: merge `main` into the branch; must keep regime sensitivity (I5) without the ≈ 3× false-alarm
   rate of regime bands (method 01) and regime Gaussians (EDA 06), and narrow the day/season structure exposed by the MCD (method 03).
2. Keep `pca_mspc.py` for a possible larger residual vector in branch 06.

### References

- Branch `method/04-pca-mspc`: `reports/pca-mspc/RESULTS.md`, `notebooks/04_pca-mspc/01_evaluation.ipynb`
- Box, G. E. P. (1954). Some theorems on quadratic forms applied in the study of analysis of variance problems, I. *Ann. Math. Statist.* 25(2), 290–302.
- Jackson, J. E. & Mudholkar, G. S. (1979). Control procedures for residuals associated with principal component analysis. *Technometrics* 21(3), 341–349.
- Nomikos, P. & MacGregor, J. F. (1995). Multivariate SPC charts for monitoring batch processes. *Technometrics* 37(1), 41–59.
- Bro, R., Kjeldahl, K., Smilde, A. K. & Kiers, H. A. L. (2008). Cross-validation of component models: a critical look at current methods. *Anal. Bioanal. Chem.* 390, 1241–1251.
- Alcalá, C. F. & Qin, S. J. (2009). Reconstruction-based contribution for process monitoring. *Automatica* 45(7), 1593–1600.
- Related: EXP-2026-10-25-002 (EDA 06), EXP-2026-10-25-007 (method 02), EXP-2026-10-25-008 (method 03).

---

<a id="exp-2026-10-25-011"></a>
## EXP-2026-10-25-011 — Structure check: which context narrows the day/season structure?

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-011
status: completed
protocol: protocol-v1
branch: main
tags: [structure, context, conditioning, calibration, heavy-tails, mcd]
```

### Context

Methods 02–04 showed that the global Σ̂ is wide because "normal" is a mixture of operating states; the MCD (method 03,
EXP-2026-10-25-008) rejects day-regime rows, midday hours and spring weeks. Before branches 05 (regime-conditional) and 06
(residual-based) — and before adding any context feature to shared code — this check measures which context variables carry the
structure. Notebook: `notebooks/00_protocol/03_structure_narrowing.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · scikit-learn 1.9.1
Seeds     : FastMCD random_state 0; bootstrap seed 0
```

### Objective

**Goal:** Find the context that narrows the day/season structure, and decide whether new context features are needed.

**Hypotheses:**
- **H-au** Regime (D13) plus existing context (diurnal clock, instantaneous weather, set-points) leaves a season component that
  new slow features (day length, trailing 24-h radiation and outdoor temperature) remove (det ratio and held-out R² improve
  measurably).
- **H-av** After conditioning, the MCD's rejections are no longer concentrated in day or spring rows.
- **H-aw** The narrower conditional ellipsoid stays calibrated on held-out weeks under the Gaussian χ²₃ limit.

### Operations

Per compartment: OLS of X on nested context sets F0 (none) … F5 (regime, UTC-hour harmonics 1–2, Iglob/Tout/AbsHumOut/Windsp,
new season features daylight_24h / iglob_24h / tout_24h, set-points), F4 per regime, and a reference with the trailing 7-day mean
of X; fitted on training ∩ fit-mask rows; residual covariance from the training residuals. Actuators excluded (feedback, D13).
Measured: det(Σ̂_e)/det(Σ̂), residual sd ratios, test R²; residual D² rate at χ²₃(0.99) on test and on validation without the
wind-down block; reweighted MCD (h = 0.75 n) on the training residuals — share rejected by regime and season; drop-one of the
season features; in-sample rate, Mardia b₂, training-quantile threshold on test, burst length and autocorrelation of D².

### Results

- **Narrowing (medians):** det ratio regime 0.175 → + diurnal 0.084 → + weather 0.044 → + season features 0.038 → + set-points
  0.008 (7-day X level: 0.005). Test R² (F1 / F2 / F3 / F5): Tair 0.65 / 0.75 / 0.82 / 0.92, logit RH 0.21 / 0.39 / 0.56 / 0.51,
  CO₂ 0.27 / 0.37 / 0.47 / 0.69.
- **Season features:** + 0.006 in det ratio, ≤ 0.02 in R²; dropping any one from F4 changes R² by ≤ 0.01.
- **MCD on the residuals:** rejected day / night 20.6 / 3.7 % (F0) → 7.5 / 7.7 % (F3); spring / winter 22.6 / 1.4 % (F0) →
  11.0 / 6.8 % (F3) → 8.3 / 7.8 % (F5); overall 7.6–8.2 % (vs 2.5 % at a Gaussian).
- **Calibration at χ²₃(0.99):** test 2.41 / 3.00 / 2.46 / 3.02 / 3.65 % for F1–F5 (global 0.42 %); validation without wind-down
  1.9–3.4 %. Training rows in-sample 2.4–3.0 %; Mardia b₂ 19–25 (Gaussian 15); training-quantile threshold → test 0.71 % (F1),
  0.80 % (F3), 1.13 % (F5); test / training median D² 0.84–1.02. Exceedance runs 2.9–3.1 rows on average; lag-1 h ACF of D²
  0.38–0.45.

### Interpretation

- The structure the MCD exposed is diurnal + weather (day/night) and strategy (season, through set-points) — all of it already in
  `features.context`. There is no separate slow seasonal level left to model.
- Conditioning narrows "normal" by up to two orders of magnitude in generalised variance and the narrowing generalises to
  held-out weeks; what fails is the Gaussian tail. This is the same mechanism behind the ≈ 3× false-alarm rates of regime bands
  (method 01) and regime Gaussians (EDA 06): within a regime, deviations are heavy-tailed and bursty.

### Negative Results

- **H-au refuted:** the new season features add no measurable narrowing.
- **H-av confirmed:** after weather conditioning the MCD rejects day and night equally; with set-points also spring and winter.
- **H-aw refuted:** conditioned residuals are heavy-tailed (2.4–3.7 % at nominal 1 %); an empirical training-quantile threshold
  restores 0.7–1.1 %.

### Status & Summary

- **Completed.** No new season features needed. **D21** (approved 2026-10-25): add only a shared UTC diurnal-harmonics helper
  (`features.diurnal`) for branches 05/06; no season features; no protocol change. Branches 05/06 should use training-residual
  empirical tails (or heavy-tailed models) for their thresholds.

### Next Steps

1. `method/05-regime-conditional` (D21 approved; `features.diurnal` available).

### References

- `notebooks/00_protocol/03_structure_narrowing.ipynb`
- Related: EXP-2026-10-25-002 (EDA 06, regime Gaussians), EXP-2026-10-25-006 (method 01, regime bands), EXP-2026-10-25-008
  (method 03, MCD).

---

<a id="exp-2026-10-25-012"></a>
## EXP-2026-10-25-012 — Method 05: regime-conditional models

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-012
status: completed
protocol: protocol-v1
branch: method/05-regime-conditional (commit 546bac4; merged into main via PR #5, 50400ea)
tags: [method-05, regime, conditioning, gmm, h1, h2, i5, calibration]
```

### Context

Fifth method under the frozen protocol (`METHODOLOGY.md` §4.5). Prior evidence: regime bands (method 01) and regime Gaussians
(EDA 06) alarm ≈ 3× nominal; the structure check (EXP-2026-10-25-011) found that regime + diurnal + weather removes the
day/season structure, that the conditioned residuals are heavy-tailed, and that a training-quantile threshold restores
calibration. Full results: `reports/regime-conditional/RESULTS.md`; notebook `notebooks/05_regime-conditional/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · scikit-learn 1.9.1
Seeds     : injection copy_seed base 0; bootstrap seed 0; GMM random_state 0
```

### Objective

**Goal:** Does conditioning on the operating state keep calibration (H2) and catch I5 without the ≈ 3× false-alarm rate, and does
it narrow "normal" enough to beat M on in-band I2 (H1)?

**Hypotheses:**
- **H-ax** (H2) Per-regime Gaussians with an empirical training tail (Ra, primary) are calibrated on clean test data.
- **H-ay** Regime conditioning detects I5 beyond its null and beyond M (paired excess > 0).
- **H-az** (H1) A calibrated conditional model detects more in-band I2 breaks than M (paired excess > 0).

### Operations

`regime_conditional.py`: **Ra** (§4.5 (a), μ_r, Σ_r per D13 regime, empirical tail of the regime's training D²; **primary,
declared before evaluation**), Ra-F (F limit), **Rc** (OLS of X on regime dummies + `features.diurnal` + Iglob/Tout/AbsHumOut/
Windsp, residual D², empirical tail), **GMM** (§4.5 (b), 1–24 components by BIC, −log p, empirical tail); all scored as −log10 tail
probability, threshold −log10 α, RBC contributions. M (method 02) and G|r (method 01) re-run on the same injections.
`evaluate_all` over the six compartments, α = 1 % and 0.1 %; per-regime diagnostics; false alarms by regime; paired I5 and in-band
I2 comparisons (2000 bootstrap resamples of events).

### Results

- **Assumptions:** within-regime cond(R) 1.5–9.3, Mardia b₂ 13.3–28.6, training rate at the F limit 0.4–5.0 %; ρ(T, CO₂) −0.62 …
  +0.57 across regimes. Narrowing vs Σ̂: Ra 0.07–0.19, Rc 0.02–0.15. GMM: BIC selects 19–24 components (cap 24 in three).
- **Calibration (α = 1 %, test):** Ra 0.73–3.52 % (mean 1.91 %; above 1 % in four of six, all week-block CIs contain 1 %);
  Ra-F mean 2.94 % (three CIs above 1 %); **Rc 0.20–1.54 % (mean 0.84 %)**, validation without wind-down 0.94 %; GMM 2.49 %;
  G|r 2.68 %; M 0.51 %. Ra false alarms concentrate in single regimes (AICU night+lamps 6.2 %, Digilog day+lamps 9.0 %).
- **Real faults:** 7/7 for Ra, Ra-F, Rc, G|r (incl. the one-row HumDef mismatch 2019-12-16 11:05); GMM and M 6/7.
- **I5 (162 events):** excess over null Ra 0.40 (0.32–0.49), Ra-F 0.46, G|r 0.33, Rc 0.20 (0.13–0.28), GMM 0.06 (−0.01–0.13),
  M −0.04; vs M: Ra +0.44, Rc +0.24 (0.17–0.32). PR-AUC Ra 0.25 / 0.33, Rc 0.25 / 0.25, M 0.05 / 0.06.
- **In-band I2 (355 events):** excess Rc 0.18 (0.14–0.23), GMM 0.20, Ra 0.09, M 0.09; paired vs M Rc +0.09 (0.04–0.14), GMM +0.11,
  Ra +0.00 (−0.04–0.05).
- **PR-AUC:** Rc best or within 0.02 of the best on I1–I4 (I1 3σ 0.80 vs M 0.69; I2 2σ 0.58 vs 0.53; I3 12 h 0.57 vs 0.44).
- **Attribution top-1:** Rc 0.90 (884), M 0.86, G|r 0.81, Ra 0.79, Ra-F 0.78, GMM 0.63.

### Interpretation

- Regime labels carry the I5 information but not the within-regime drift: per-regime models are narrow and shift between weeks.
  Continuous exogenous context (diurnal, weather) absorbs that drift — Rc is narrower than Ra *and* calibrated.
- The calibrated Rc trades half of Ra's I5 sensitivity for nominal false alarms; it is the first calibrated model that beats M
  on correlation breaks inside the marginal range (H1) and on attribution (H3 groundwork).
- GMM with BIC becomes a 19–24-component density estimate: flexible enough to see in-band breaks, not stable enough out of sample,
  and blind to I5 without context.

### Negative Results

- **H-ax refuted:** Ra 1.9× nominal (Ra-F 2.9×); regime-only conditioning does not restore calibration (H2 in its PROJECT.md form).
- **H-ay confirmed** for Ra, Ra-F, Rc and G|r; not for the context-free GMM.
- **H-az confirmed** for Rc (+0.09, CI 0.04–0.14).

### Status & Summary

- **Completed and merged** into `main` (PR #5, branch kept). The declared primary (Ra) is not calibrated; the context regression
  Rc is the best detector so far (calibrated, 7/7 real faults, I5, in-band I2, attribution).

### Next Steps

1. `method/06-residual-based`: start from Rc — add set-points and dynamics (VARX / Kalman), keep the empirical training-residual
   tail; targets I3 and slow I4.
2. `method/07-mewma` on Rc residuals rather than raw X.

### References

- Branch `method/05-regime-conditional`: `reports/regime-conditional/RESULTS.md`, `notebooks/05_regime-conditional/01_evaluation.ipynb`
- Schwarz, G. (1978). Estimating the dimension of a model. *Ann. Statist.* 6(2), 461–464 (BIC).
- Alcalá, C. F. & Qin, S. J. (2009). Reconstruction-based contribution for process monitoring. *Automatica* 45(7), 1593–1600.
- Related: EXP-2026-10-25-002 (EDA 06), EXP-2026-10-25-006 (method 01), EXP-2026-10-25-007 (method 02), EXP-2026-10-25-011
  (structure check).

---

<a id="exp-2026-10-25-013"></a>
## EXP-2026-10-25-013 — Method 06: residual-based detectors (VARX, Kalman)

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-013
status: completed
protocol: protocol-v1
branch: method/06-residual-based (commit c1788e5; merged into main via PR #6, fc8781f)
tags: [method-06, varx, kalman, innovations, whitening, setpoints, interior-check, d22]
```

### Context

Sixth method under the frozen protocol (`METHODOLOGY.md` §4.6). Method 05 (EXP-2026-10-25-012) left the context regression Rc as
the calibrated reference and named I3 / slow I4 as the remaining targets; EXP-2026-10-25-011 found that set-points carry most of
the CO₂ structure. Full results: `reports/residual-based/RESULTS.md`; notebook `notebooks/06_residual-based/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · statsmodels 0.15.0
Seeds     : injection copy_seed base 0; bootstrap seed 0
```

### Objective

**Goal:** Does modelling the dynamics (VARX, Kalman) whiten the residuals and fix the false-alarm inflation (§4.6), and does it
catch I3 and slow I4?

**Hypotheses:**
- **H-ba** (§4.6) Whitened one-step innovations make the χ²₃ threshold valid (V-χ² calibrated).
- **H-bb** The primary VARX with an empirical tail is calibrated on clean test data.
- **H-bc** Dynamic residuals detect I3 and I4 better than the static Rc (paired excess > 0).
- **H-bd** (added after the harness run, tested before conclusions) VARX detections of I2–I5 reflect the anomalous state, not the
  edges of the injected events (interior excess > 0).

### Operations

`residual_based.py`: **V** (VARX(p), exogenous = Rc design + 11 set-points, p ∈ {1, 2, 3, 6, 12} by BIC, empirical training tail;
**primary, declared before evaluation**), V-χ², K (steady-state Kalman local level on the static residual, MLE variances via
`statsmodels`), S (static residual with set-points); Rc and M re-run on the same injections. `evaluate_all` over six compartments,
α = 1 % and 0.1 %; ACF, Mardia, alarm-run lengths; paired comparisons; boundary check per event (onset, end jump, interior
[start + 15 min, end − 15 min] vs the same windows on clean data). During the run `scipy.stats.chi2.logsf` returned −inf for
D² > ≈ 1400 → shared fix `greenhouse_ad.tails` (main `53270ae`); the interior check became a harness metric (D22, main `b0477db`);
the notebook was re-run on the shared code and reproduced every earlier output.

### Results

- **Models:** BIC selects VARX(6) everywhere; Kalman gains 0.64–1.00 (≈ first differencing). Lag-1 ACF of the Tair residual
  0.96 (Rc) / 0.91 (S) → 0.11 (V); innovations Mardia b₂ 58–65.
- **Calibration (α = 1 %, test):** V 0.52–1.38 % (mean 0.92 %), validation 1.02 % with / 0.82 % without the wind-down block;
  K 1.12 %; S 1.23 %; Rc 0.84 %; **V-χ² 4.59 %**.
- **Clustering:** mean alarm run 1.19 rows (V) vs 1.86 (Rc); 2.27 vs 0.93 notifications per day.
- **Real faults:** S, Rc, V-χ² 7/7; V, K 6/7.
- **Harness recall V:** I1 2σ 0.99, I2 0.74–0.97, I5 0.97–0.98 (median delay 0 min); PR-AUC I2 0.12–0.17, I5 0.07–0.09.
- **Boundary check:** V onset alarms I2 70 %, I5 83 %; end-jump-only I3 31 %, I4 22 %; interior excess V +0.02 / −0.06 / +0.04 /
  −0.01 (I2 / I3 / I4 / I5), K ≈ 0; S +0.42 / +0.15 / +0.38 / +0.51; Rc +0.26 / +0.10 / +0.47 / +0.17 (harness D22 columns identical).
- **S:** best point-wise PR-AUC so far except I1 3σ / 6σ (I2 2σ 0.64, I3 12 h 0.66, I4 4σ 0.92, I5 0.45 / 0.51); paired excess vs
  Rc in-band I2 +0.12 (0.08–0.18), I3 +0.04 (0.01–0.08), I5 +0.25 (0.17–0.34), I4 −0.11 (higher null).
- **Attribution top-1:** Rc 0.90, V 0.87, S 0.86, M 0.86, K 0.82.

### Interpretation

- One-step innovations are change detectors: calibrated, immune to slow level changes (wind-down), immediate on jumps — and blind
  to a persistent state once it has started (the lags or the adaptive level follow it). Their harness recall on I2–I5 is an
  artefact of injection edges, now exposed by the D22 interior metric.
- The χ² failure is a tail property: whitening fixes dependence, not shape.
- Set-points, not dynamics, are the gain of this branch (S).

### Negative Results

- **H-ba refuted:** V-χ² 4.6 % at nominal 1 %.
- **H-bb confirmed:** V 0.92 %.
- **H-bc refuted** for V and K (interior excess ≈ 0 on I3/I4; I4 excess −0.21 vs Rc at the harness level); S improves I3 slightly.
- **H-bd refuted:** V's I2–I5 detections are edge effects.

### Status & Summary

- **Completed and merged** into `main` (PR #6, branch kept). Shared outcomes: `greenhouse_ad.tails` (underflow fix) and the D22
  interior check. Best state detector so far: S; best change detector: V.

### Next Steps

1. `method/07-mewma`: charts on the static residual S (accumulate persistent offsets); targets I3, I4, delay; report interior recall.
2. Final comparison: consider S (state) + V (change) as a combined detector.

### References

- Branch `method/06-residual-based`: `reports/residual-based/RESULTS.md`, `notebooks/06_residual-based/01_evaluation.ipynb`
- Durbin, J. & Koopman, S. J. (2012). *Time Series Analysis by State Space Methods*, 2nd ed. Oxford University Press (local level model).
- Related: EXP-2026-10-25-011 (structure check), EXP-2026-10-25-012 (method 05).

---

<a id="exp-2026-10-25-014"></a>
## EXP-2026-10-25-014 — Method 07: multivariate control charts (MEWMA, MCUSUM)

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-014
status: completed
protocol: protocol-v1
branch: method/07-mewma (commit 5f0be74; merged into main via PR #7, 9811202)
tags: [method-07, mewma, mcusum, control-chart, persistent-faults, arl, interior-check]
```

### Context

Seventh method under the frozen protocol (`METHODOLOGY.md` §4.7). Method 06 (EXP-2026-10-25-013) showed that one-step innovations
detect only changes and that the static residual S (context + set-points) keeps persistent offsets; the D22 interior check is
available in the harness. Targets: I3, I4, detection delay. Full results: `reports/mewma/RESULTS.md`; notebook
`notebooks/07_mewma/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · statsmodels 0.15.0
Seeds     : injection copy_seed base 0; bootstrap seed 0
```

### Objective

**Goal:** Does accumulating the context residual detect persistent faults (stuck values, drifts) that static and one-step models
miss, at a calibrated false-alarm rate?

**Hypotheses:**
- **H-be** The textbook Σ_Z = λ/(2 − λ) Σ_e holds for the static residuals (det ratio ≈ 1).
- **H-bf** The primary MEWMA (λ = 0.05 on S, training tail) is calibrated on clean test data.
- **H-bg** It detects I3 and I4 better than S and V by the interior metric (paired excess > 0).
- **H-bh** It detects I4 earlier than S (median delay).

### Operations

`mewma.py`: MEWMA (Σ_Z estimated on training rows) and Crosier's MCUSUM (whitened residuals, k = 0.5) on S or on the VARX
innovation; −log10 training- or validation-tail scores; RBC of the chart vector. Variants **E** (MEWMA λ = 0.05 on S, training
tail; **primary, declared before evaluation**), E-0.2, E-0.01, E-val (validation tail), C (MCUSUM on S), C-V (MCUSUM on VARX
innovations — added after a pre-evaluation sanity check showed that C never resets; the primary was not changed); S, V, M re-run
on the same injections. `evaluate_all` over six compartments, α = 1 % and 0.1 %, incl. D22 interior columns; Σ_Z ratio; alarm-run
length, notifications per day, ARL₀; paired interior and harness comparisons (2000 bootstrap resamples of events).

### Results

- **Σ_Z:** det(empirical) / det(textbook) 3,190–8,718 (λ = 0.05), 207–350 (0.2), 27,000–99,600 (0.01) → per variable 2.4–6.8× wider.
- **Calibration (α = 1 %, test):** E 0.00–2.86 % (mean 1.31 %; no interval above 1 %); validation 4.36 % with / 2.20 % without the
  wind-down block. E-0.2 1.07 %, E-0.01 2.03 %, E-val 0.29 %, C-V 2.08 %, **C 38–73 %**.
- **Alarm stream:** E mean run 31 rows, 0.19 notifications/day, ARL₀ 168 h (S 1.34/day, V 2.26/day); E-0.2 0.27/day.
- **Real faults:** E-0.2 and S 7/7, C-V 6/7, E 4/7, E-val 3/7, E-0.01 2/7.
- **Interior excess (pooled):** E I3 0.24, I4 0.70 (12 h stuck 0.53; 3–4σ drift 0.86–0.89); paired vs S I3 +0.09 (0.06–0.13),
  I4 +0.32 (0.25–0.38), in-band I2 −0.12 (−0.17 – −0.07), I5 −0.20 (−0.29 – −0.11); vs V I3 +0.30, I4 +0.65. E-0.01 I4 0.75
  (+0.37 vs S).
- **Spikes:** E I1 excess 0.02–0.18 (S 0.63–0.94).
- **Delay of detected I4:** E 7.5–15 h, S 7–11 h, C-V 3–14 h.
- **PR-AUC:** E-0.2 best of all methods so far for I2 (2σ 0.66), I3 (12 h 0.68), I5 (3 h 0.61); close to S on I4.
- **Attribution top-1:** E-0.2 0.91, E-val 0.91, E 0.87, S 0.86, C-V 0.85, C 0.39.

### Interpretation

- Accumulating the context residual turns persistent offsets into evidence: the best stuck-value and drift detection of all
  methods, delivered as rare, long alarm episodes (about one per week).
- The memory length λ trades persistent faults against spikes and short faults; λ = 0.2 keeps both reasonably (7/7 real faults).
- Charts also accumulate legitimate level shifts (wind-down) — the opposite trade-off to the VARX innovation.
- With strongly autocorrelated residuals the textbook covariance and MCUSUM's reset condition both fail; estimated Σ_Z and
  near-independent inputs are required.

### Negative Results

- **H-be refuted** (ratios 10²–10⁵).
- **H-bf partly supported:** test 1.31 % with all intervals containing or below 1 %, but 4.4 % on validation with the wind-down block.
- **H-bg confirmed** for I3 and I4 (vs S and V).
- **H-bh refuted:** detected I4 events are not found earlier (7.5–15 h vs 7–11 h); more drifts are detected.

### Status & Summary

- **Completed and merged** into `main` (PR #7, branch kept). Persistent faults: E / E-0.01 on S; best compromise: E-0.2.

### Next Steps

1. `method/08-benchmarks`: Isolation Forest, LOF, autoencoder; empirical validation thresholds; contribution protocol where
   possible; report the D22 interior metric.
2. Final comparison on `main`: consider combined detectors (S or V + a chart on S).

### References

- Branch `method/07-mewma`: `reports/mewma/RESULTS.md`, `notebooks/07_mewma/01_evaluation.ipynb`
- Lowry, C. A., Woodall, W. H., Champ, C. W. & Rigdon, S. E. (1992). A multivariate exponentially weighted moving average control
  chart. *Technometrics* 34(1), 46–53.
- Crosier, R. B. (1988). Multivariate generalizations of cumulative sum quality-control schemes. *Technometrics* 30(3), 291–303.
- Related: EXP-2026-10-25-013 (method 06), EXP-2026-10-25-011 (structure check).

---

<a id="exp-2026-10-25-015"></a>
## EXP-2026-10-25-015 — Method 08: black-box benchmarks (Isolation Forest, LOF, autoencoder)

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-015
status: completed
protocol: protocol-v1
branch: method/08-benchmarks (commit bbb9ac8; merged into main via PR #8, d3a1473)
tags: [method-08, benchmarks, isolation-forest, lof, autoencoder, white-box-vs-black-box]
```

### Context

Last method branch (`METHODOLOGY.md` §4.8): black-box detectors as a benchmark for the white-box methods, not as production
candidates. White-box references from methods 02, 06, 07. Full results: `reports/benchmarks/RESULTS.md`; notebook
`notebooks/08_benchmarks/01_evaluation.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · scikit-learn 1.9.1
Seeds     : injection copy_seed base 0; bootstrap seed 0; model random_state 0
```

### Objective

**Goal:** Are the white-box methods competitive with standard black-box anomaly detectors given the same information?

**Hypotheses:**
- **H-bi** The primary Isolation Forest on X + context detects the injected and real faults at least as well as the static residual
  S (paired interior excess ≥ 0).
- **H-bj** The best black-box benchmark beats the best white-box model on at least one anomaly type.
- **H-bk** Validation-tail thresholds (§4.8) are calibrated on clean test data.

### Operations

`benchmarks.py`: Isolation Forest (200 trees), LOF (novelty, k = 20, 10,000-row training subsample), dense autoencoder (MLP
32–4–32, tanh, early stopping; D² of the X reconstruction error) on X + `residual_based.exog` (22 context columns), standardised;
−log10 validation- or training-tail scores; RBC on the autoencoder error, occlusion contributions for IF/LOF. Variants **IF-C**
(**primary, declared before evaluation**), IF-X, LOF-C, AE-C, IF-C-tr; S, E-0.2, M re-run on the same injections. `evaluate_all`
over six compartments incl. D22; paired comparisons (2000 bootstrap resamples of events); one-row summary per detector.

### Results

- **Calibration (α = 1 %, test):** IF-C 0.77 %, IF-X 0.39 %, LOF-C 0.42 %, AE-C 0.76 %, IF-C-tr 1.01 %; validation 0.98 % by
  construction (0.28–0.56 % without the wind-down block).
- **Real faults:** AE-C 7/7, LOF-C 4/7, IF-X 2/7, IF-C and IF-C-tr 0/7 (S, E-0.2 7/7; M 6/7).
- **Type means (I1 excess; I2–I5 interior excess):** IF-C 0.01 / 0.02 / 0.00 / 0.06 / 0.00; AE-C 0.71 / 0.13 / 0.09 / 0.47 /
  0.14; S 0.85 / 0.42 / 0.15 / 0.38 / 0.51; E-0.2 0.42 / 0.41 / 0.24 / 0.65 / 0.51.
- **Mean PR-AUC:** S 0.58, AE-C 0.51, E-0.2 0.45, M 0.43, LOF-C 0.36, IF-X 0.31, IF-C 0.20.
- **Paired AE-C − S:** I4 +0.08 (0.02–0.16); I1 −0.14, in-band I2 −0.22, I3 −0.06, I5 −0.36 (all CIs below 0). IF-C − S: −0.14 …
  −0.84 on every type.
- **Attribution top-1:** LOF-C 0.92 (285 events), E-0.2 0.91, AE-C 0.89, S 0.86, IF-C 0.56 (120).

### Interpretation

- The signal lies in the conditional structure (X given regime, weather, set-points). Residual models encode it; Isolation
  Forest and LOF in the joint 25-dimensional space spend their capacity on context dimensions; Isolation Forest additionally
  saturates beyond the training range. The autoencoder recovers part of the structure through its shared code.
- White-box detectors deliver the explanation by construction; the benchmarks need a proxy (occlusion) or a residual.

### Negative Results

- **H-bi refuted:** IF-C below S on every type (0/7 real faults).
- **H-bj refuted:** the best benchmark (AE-C) wins against S only on I4 (+0.08) and is below the best white-box model on every type
  (I4: E-0.2 0.65 vs 0.47).
- **H-bk refuted:** validation-tail thresholds are conservative on test (wind-down, D15).

### Status & Summary

- **Completed and merged** into `main` (PR #8, branch kept). All eight method branches are merged; the white-box methods are better
  than the black-box benchmarks on these data.

### Next Steps

1. Final comparison on `main` (D5): all detectors under one table, pooled metrics with CIs; candidate combined detectors.
2. Revisit PROJECT.md hypotheses H1–H4 with the branch results.

### References

- Branch `method/08-benchmarks`: `reports/benchmarks/RESULTS.md`, `notebooks/08_benchmarks/01_evaluation.ipynb`
- Liu, F. T., Ting, K. M. & Zhou, Z.-H. (2008). Isolation forest. *Proc. IEEE ICDM*, 413–422.
- Breunig, M. M., Kriegel, H.-P., Ng, R. T. & Sander, J. (2000). LOF: identifying density-based local outliers. *Proc. ACM SIGMOD*, 93–104.
- Related: EXP-2026-10-25-013 (method 06), EXP-2026-10-25-014 (method 07).

---

<a id="exp-2026-10-25-016"></a>
## EXP-2026-10-25-016 — Final comparison of all methods; hypotheses H1–H4

```yaml
date: 2026-10-25
experiment_id: EXP-2026-10-25-016
status: completed
protocol: protocol-v1
branch: main (after PRs #1–#8)
tags: [final-comparison, combined, h1, h2, h3, h4, risk-windows, recommendation]
```

### Context

All eight method branches are merged (D5). This experiment re-runs the primaries and the best variants of every branch under one
harness, adds three combined detectors (`detectors.combined`), pools the metrics with intervals, tests H4 for the first time and
gives verdicts on H1–H4. Report: `reports/final-comparison/RESULTS.md`; notebook `notebooks/09_final-comparison/01_comparison.ipynb`.

### Environment

```text
Execution : Windows 11, uv-managed .venv · Python 3.12.6 · pandas 3.1.0 · numpy 2.5.4 · scipy 1.18.1 · scikit-learn 1.9.1 · statsmodels 0.15.0
Seeds     : injection copy_seed base 0; bootstrap seed 0; model random_state 0
```

### Objective

**Goal:** Compare all detectors on equal terms and decide which hypotheses hold.

**Hypotheses:**
- **H-bl** A combination of a state detector and an accumulating chart (K-SE) dominates its components (top group on every
  category).
- **H-bm** (H4) Alarms are more frequent inside D16 risk windows than outside (rate ratio > 1, interval above 1).

### Operations

15 detectors (G, M, R75, P\*, Ra, Rc, S, V, E, E-0.2, IF-C, AE-C, K-SE = S ⊕ E-0.2, K-VE = V ⊕ E, K-SVE = S ⊕ V ⊕ E; ⊕ = Bonferroni max of
−log10 p at α/k), design declared before running. `evaluate` per compartment; clean-data alarms at α = 1 % from a second fit per
detector and compartment; pooled test rate with a (compartment × week-block) cluster bootstrap; per-type excess (I1) / interior
excess (I2–I5, D22) with an event bootstrap; best-per-category with overlapping intervals; H4 rate ratio inside/outside
`physics.risk_windows` (D16, unflagged RH) on clean val + test rows, cluster bootstrap, D = 1, 2, 4, 6 h. Smoke test of all cells on
a 3-detector / 2-compartment copy before the full run; results cached in `data/processed/final_comparison.pkl`.

### Results

- **Reproducibility:** all per-type numbers equal the branch reports.
- **Calibration (pooled test, α = 1 %):** intervals contain or lie below 1 % for all detectors except Ra 1.91 % (1.16–2.76) and
  R75 2.51 % (1.36–3.81).
- **Best per category (not distinguishable):** I1 K-VE 0.93 (V, K-SVE); I2 S 0.42 (E-0.2, K-SE); in-band I2 E-0.2 0.34 (S, K-SE);
  I3 E 0.24 (E-0.2); I4 E 0.69 (E-0.2); I5 S 0.51 (Ra, E-0.2, K-SE).
- **E-0.2:** top group in 5 of 6 categories (not I1, 0.42); 1.07 % (0.48–1.76); 7/7 real faults; 0.27 notifications/day;
  attribution 0.91; PR-AUC 0.45. **S:** PR-AUC 0.57 (best), 1.34 notifications/day, I3 0.15, I4 0.38.
- **K-SE:** I1 0.83, in-band I2 0.26, I3 0.16, I4 0.45, I5 0.43; 0.72 notifications/day — below E-0.2 on I3/I4.
- **H4:** ratio inside/outside ≤ 1.30 for all detectors at D = 4 h, no interval above 1; R75 0.34 (0.13–0.66) and IF-C 0.06
  below 1; at D = 6 h point ratios 1.3–1.6 for the context models.

### Interpretation

- The detectors specialise: change detectors for spikes, accumulating charts for persistent faults, static context residuals for
  correlation breaks and context swaps. The MEWMA with short memory on the static residual covers the most ground.
- Bonferroni combination dilutes each component (α/k): combining adds the union of strong signals but loses the marginal ones.
- Humid risk windows are normal operation in these compartments; anomaly detectors find nothing special in them.

### Negative Results

- **H-bl refuted:** K-SE is not in the top group for I1, I3 and I4.
- **H-bm refuted** (H4 not supported).
- **PROJECT.md hypotheses:** H1 supported; H2 mostly refuted and reframed (global model calibrated; regime-only conditioning
  miscalibrated; context residuals with empirical tails calibrated; χ² fails through heavy tails; real risk = strategy changes);
  H3 split refuted, attribution supported (RBC 0.86–0.91); H4 not supported.

### Status & Summary

- **Completed.** **D23** (approved 2026-10-25): E-0.2 is the recommended single detector; K-SE the spike-sensitive
  alternative.

### Next Steps

1. Revise `PROJECT.md` (v0.3) with the H1–H4 verdicts and the D23 recommendation.

### References

- `reports/final-comparison/RESULTS.md`, `notebooks/09_final-comparison/01_comparison.ipynb`, `src/greenhouse_ad/detectors/combined.py`
- Related: EXP-2026-10-25-006 … -015 (methods 01–08), EXP-2026-10-25-003 (EDA 07, D16).


<a id="exp-2026-10-26-001"></a>
## EXP-2026-10-26-001 — Data provenance correction: Kaggle mirror, not the 4TU archive

```yaml
date: 2026-10-26
experiment_id: EXP-2026-10-26-001
status: completed
tags: [data-provenance, documentation, reproducibility]
related: [EXP-2026-10-24-002]
```

### Objective

Correct the documented source of `data/raw/`. EXP-2026-10-24-002 assumed a manual download of the 4TU archive
(`AutonomousGreenhouseChallenge_edition2.7z`) and left the MD5 check open (its Next Step 5). Hypothesis: the copy in `data/raw/`
did not come from that archive, so the MD5 check cannot apply.

### Operations

- Source confirmed by the project owner (2026-10-26): Kaggle dataset [`piantic/autonomous-greenhouse-challengeagc-2nd-2019`](https://www.kaggle.com/datasets/piantic/autonomous-greenhouse-challengeagc-2nd-2019).
- Kaggle page read (2026-10-26): no licence and no provenance (no 4TU record or DOI) stated.
- Searched the repository for `.7z` / MD5 / `py7zr` references (`git grep`); `py7zr` is imported nowhere.

### Results

- **Hypothesis confirmed:** the files come from the Kaggle mirror; there is no `.7z` to check, and integrity against the 4TU
  archive is not verified. The file structure matches the 4TU description (6 compartment folders × 7 CSV, `Weather/`,
  `ReadMe.pdf`, `Economics.pdf`), which is consistent with a mirror but is not a byte-level check.
- `METHODOLOGY.md` §5 stated "Archive verified by MD5" — wrong; corrected.
- Corrected: `PROJECT.md` §4.1 (new "Copy used" row; licence and DOI kept from the original 4TU record), `METHODOLOGY.md` §3 step 1
  and §5, `CLAUDE.md`, `data/DATA_DICTIONARY.md` header; `PROGRESS.md` next action "keep the `.7z`" removed;
  `py7zr` removed from the `dev` dependency group (`uv remove --dev py7zr`, `uv.lock` updated).
- No result changes: every analysis reads the extracted CSV files, which are unchanged.

### Status & Summary

- **Completed.** EXP-2026-10-24-002 Next Step 5 is closed as not applicable. Citation stays the 4TU record
  (DOI 10.4121/uuid:88d22c60-21b3-4ea8-90db-20249a5be2a7, CC0); the Kaggle copy is named as the copy used.
- Optional later check: download the 4TU archive by hand and compare file hashes with `data/raw/`.


<a id="exp-2026-10-26-002"></a>
## EXP-2026-10-26-002 — Literature TODO: Baptista duration classes and Prenger & Ling VPD limits

```yaml
date: 2026-10-26
experiment_id: EXP-2026-10-26-002
status: completed
tags: [literature, H4, risk-window, D16]
related: [EXP-2026-10-25-003, EXP-2026-10-25-016]
```

### Objective

Close `PROGRESS.md` next action 15 (EXP-2026-10-25-003 Next Step 2): obtain (a) the RH > 90 % duration classes of Baptista
et al. 2012 and (b) the Prenger & Ling VPD limits first-hand, and check whether either changes the H4 risk window (D16).
Hypotheses, declared before reading: (a) the duration classes cannot be read from open sources; (b) if the VPD limits are
confirmed, a VPD < 0.2 kPa window is close to the D16 window (RH > 90 % at 18–22 °C ⇔ VPD < 0.21–0.26 kPa) and does not
change the H4 verdict.

### Operations

1. Baptista et al. 2011 (*Acta Hort.* 893) and 2012 (*Crop Prot.* 32): downloaded the open PDFs from the Évora repository
   (`rdpc.uevora.pt`, `dspace.uevora.pt`); web search for the risk-level table.
2. Prenger & Ling: the Ohioline URL for AEX-800 returns 404; web search found the HTML fact sheet **AEX-804-01** ("Greenhouse
   Condensation Control: Understanding and Using Vapor Pressure Deficit (VPD)", OSU Extension header) mirrored on a course page
   of National Taiwan University (`ecaaser5.ecaa.ntu.edu.tw/class-cea/…`); read in full.
3. On unflagged (Tair, RH) rows of every compartment: share of rows with RH > 90 %, VPD < 0.2 kPa, VPD < 0.43 kPa
   (`physics.vapour_pressure_deficit`); overlap; 4-h windows of each condition (`physics.humid_runs`) and their Jaccard overlap.
4. H4 rate ratio (method of the final comparison, EXP-2026-10-25-016 §5, cluster bootstrap, seed 0) with VPD < 0.2 kPa ≥ 4 h
   windows, from the cached clean-data alarms (`data/processed/final_comparison.pkl`); the RH ratios were recomputed alongside
   as a reproduction check.

### Results

**(a) Baptista et al. — still not accessible.** Both repository PDFs contain only the first page (2011: title, abstract,
start of the introduction; 2012: author version of the abstract). Both abstracts confirm that "disease risk levels were
defined as a function of the duration of periods with RH > 90 %", but the classes themselves are in the paywalled full text
(DOI 10.1016/j.cropro.2011.11.005). Hypothesis (a) confirmed.

**(b) Prenger & Ling — confirmed first-hand (secondary in nature).** AEX-804-01 (authors J.J. Prenger, P.P. Ling; year not
printed — the `-01` suffix and its reference to the AEX-800 series of 2000 indicate ≈ 2001): "fungal pathogens survive best
below 0.062 psi VPD (< 0.43 kPa). Furthermore, disease infection is most damaging below 0.030 psi (0.20 kPa). Thus, the
greenhouse climate should be kept above 0.030 psi (0.20 kPa)". Table 1 maps 0.20 kPa to RH 83.0 / 89.0 / 91.5 / 95.5 % at
10 / 16 / 20 / 30 °C. The fact sheet attributes the two values to "several studies" without naming them (its reference list is
general: Elad et al. 1996, Grange & Hand 1987, …) — an extension source, not a primary study.

**Data check (unflagged rows).**

| Compartment | RH > 90 % | VPD < 0.2 | VPD < 0.43 | P(VPD < 0.2 \| RH > 90) | P(RH > 90 \| VPD < 0.2) | 4-h windows RH / VPD (% of time) | Jaccard | median Tair when RH > 90 |
|---|---|---|---|---|---|---|---|---|
| Reference | 20.4 % | 12.5 % | 54.2 % | 0.57 | 0.93 | 13.1 / 5.7 | 0.44 | 22.7 °C |
| AICU | 26.7 | 16.5 | 64.2 | 0.62 | 1.00 | 20.1 / 13.5 | 0.66 | 19.6 |
| Automatoes | 26.8 | 13.6 | 61.5 | 0.48 | 0.94 | 12.5 / 4.7 | 0.26 | 21.3 |
| Digilog | 12.1 | 5.7 | 54.7 | 0.45 | 0.96 | 5.5 / 2.3 | 0.38 | 20.5 |
| IUACAAS | 29.9 | 25.4 | 61.4 | 0.81 | 0.95 | 21.8 / 18.9 | 0.81 | 17.9 |
| TheAutomators | 23.5 | 14.1 | 54.5 | 0.59 | 0.98 | 14.3 / 8.3 | 0.57 | 19.8 |

- VPD < 0.2 kPa is almost a **subset** of RH > 90 % (93–100 % of its rows), and stricter: humid nights here are warm (median
  18–23 °C), where 0.2 kPa means RH ≳ 91–93 %. 4-h VPD windows cover 2.3–18.9 % of time (RH: 5.5–21.8 %).
- **VPD < 0.43 kPa holds on 54–64 % of all rows** — normal operation, unusable as a risk window.

**H4 with VPD < 0.2 kPa ≥ 4 h windows** (clean val + test, 8.9 % of rows in windows): rate ratio inside / outside, e.g. M 0.87
(0.12–2.69), Rc 1.11 (0.14–3.14), S 0.87 (0.19–2.11), V 1.18 (0.16–2.64), E-0.2 0.74 (0.06–2.03), Ra 1.31 (0.45–2.59), R75 0.37
(0.08–0.97), IF-C 0.01 (0.00–0.04); **no interval above 1**. The recomputed RH ratios reproduce EXP-2026-10-25-016 (e.g. V
1.30, R75 0.34, IF-C 0.06).

### Status & Summary

- **Completed.** (a) negative: the Baptista duration classes remain unread — the 4 h of D16 stays a labelled proxy;
  closing the TODO needs the publisher full text (library access), not more searching. (b) the VPD limits are now verified
  first-hand, but in an extension fact sheet that does not name its studies.
- Hypothesis (b) partly refuted: VPD < 0.2 kPa windows are not "close" to D16 windows — they are a stricter subset (Jaccard
  0.26–0.81) — but the H4 verdict (not supported) is unchanged.
- **D24** (approved 2026-10-26): keep D16 as the primary risk window; add VPD < 0.20 kPa sustained ≥ 4 h (Prenger & Ling AEX-804-01) as a
  secondary definition reported with H4; do not use 0.43 kPa.

### References

- Prenger J.J., Ling P.P. (≈ 2001). Greenhouse Condensation Control: Understanding and Using Vapor Pressure Deficit (VPD).
  Fact Sheet AEX-804-01, Ohio State University Extension. Mirror read: http://ecaaser5.ecaa.ntu.edu.tw/class-cea/Greenhouse%20Condensation%20Control%20VPD,%20AEX-804-01.htm
- Baptista F.J., Bailey B.J., Meneses J.F. (2011, 2012) — see EXP-2026-10-25-003; full text: https://doi.org/10.1016/j.cropro.2011.11.005 (paywalled).
- Related: EXP-2026-10-25-003 (EDA 07, D16), EXP-2026-10-25-016 (H4).


<a id="exp-2026-10-26-003"></a>
## EXP-2026-10-26-003 — Set-point leakage (review issue 1): are the `*_vip` exogenous or feedback? (next action 17a)

```yaml
date: 2026-10-26
experiment_id: EXP-2026-10-26-003
status: completed
tags: [protocol-check, context, set-points, leakage, S, E-0.2]
related: [EXP-2026-10-25-001, EXP-2026-10-25-011, EXP-2026-10-25-013, EXP-2026-10-25-016]
protocol: protocol-v1 (unchanged — choosing context columns is a detector setting)
```

### Objective

S and E-0.2 condition on all 11 realised set-points (`features.SETPOINT_COLS`). If a `*_vip` is computed by the controller from
the measured climate (feedback), synthetic injections — which change X but not the context — leave it reflecting the true
climate, inflating detection; in a real sensor fault it would follow the faulty reading and mask the fault. `ReadMe.pdf` p. 7
lists the `*_vip` as "realized setpoints" without their inputs, so the inputs are established from the data.

**Prior (written in `PROGRESS.md` 17a before testing):** feedback — `dx_vip`, `t_ventlee_vip`, `t_ventwind_vip`,
`window_pos_lee_vip`; likely feedback — `t_rail_min_vip`, `t_grow_min_vip`; uncertain — `co2_vip`; likely exogenous —
`t_heat_vip`, `assim_vip`, `scr_enrg_vip`, `scr_blck_vip`.

**Response test (declared before running).** Per compartment and set-point, on **training rows only** (blocked split `train` ∩
`fit_mask`, D18 — the choice of context columns is a detector setting, so it must not use validation or test data):

- base: vip_t ~ 1 + regime dummies + UTC-hour harmonics + instantaneous weather (`ContextRegression.design`, the context of
  S without set-points) + own lags vip_{t−1} … vip_{t−6};
- full: base + X lags x_{t−1} … x_{t−6} (Tair, logit RH, CO₂; 18 columns) — a Granger-type test: does the past climate predict
  the set-point beyond its own history and the exogenous context?
- statistic: **out-of-sample partial R²** = 1 − SSR_full / SSR_base, both SSR from leave-one-training-week-out predictions
  (fitted on the other training weeks). Change from the `PROGRESS.md` sketch ("ΔR² > 0.01"): with own lags the base R² is
  ≈ 1 for these step-like series, so an absolute ΔR² is capped by 1 − R²_base and would call everything exogenous; the
  partial R² is the share of the remaining (unexplained) variation that past X explains. Out-of-sample because an in-sample
  partial R² is ≥ 0 by construction, so "CI excluding 0" would be automatic.
- 95 % interval: bootstrap over training weeks (B = 2000, seed 0) of the per-week SSR pairs.
- **Cut-off: feedback if partial R² > 0.01 and the interval's lower bound > 0**; otherwise exogenous. A set-point with no
  variation in training is exogenous (carries no X information).
- Exogenous-only context for 17b: per compartment, the set-points classified exogenous there (D17: per-compartment models);
  sensitivity variant: the set-points exogenous in all six compartments.

**Hypothesis H-17a (falsifiable):** the prior holds — the four "feedback" set-points are feedback in ≥ 4 of 6 compartments and
the four "likely exogenous" ones are exogenous in ≥ 4 of 6.

**Qualitative check:** Reference real faults where the controller read the faulty value (01-28 19:35, 01-30 19:05, 01-30
23:40, 01-31 10:30; `humdef_mismatch` events 12-16 and 01-08 excluded — the controller saw other values than logged): which
set-points change during the event, compared with the same clock window on the day before and after.

**Ablation 17b (declared before running, after the 17a classification).** Variants of S and E-0.2 with the set-point columns
(i) all 11 (= S, E-0.2 of the final comparison), (ii) **exogenous-only** per compartment (primary), (iii) exogenous in all six
compartments, (iv) none. Same harness and seeds as EXP-2026-10-25-016; same pooled metrics (calibration with (compartment,
week) cluster interval, real faults, per-type excess — I1 harness, I2–I5 interior — with a 95 % event-bootstrap interval,
PR-AUC, notifications/day, attribution). Leakage upper bound = paired per-event difference (i) − (ii) per category with its
event-bootstrap interval. Top group = interval overlapping the best detector's, among the 15 candidates of the final comparison
plus the new variants. Decision rule (from `PROGRESS.md` 17b, made operational here): the recommendation switches to the
exogenous-only E-0.2 in any case; it **"stays in the top group"** if it is in the top group in at least the five categories where
E-0.2 was (I2, in-band I2, I3, I4, I5), is calibrated (pooled interval contains or lies below 1 %) and detects ≥ 6/7 real
faults → D23 stands with a note; it **"drops clearly"** if it leaves the top group in ≥ 2 of those five categories or fails
calibration or real faults → revise the H1 evidence and D23. In between (one category lost) → D23 stands, the lost category
is named in the note.

### Operations

- `notebooks/00_protocol/04_setpoint_leakage.ipynb` (executed with `jupyter nbconvert --execute`; results cached in
  `data/processed/setpoint_leakage.pkl`): response test as declared (leave-one-training-week-out SSR from per-week cross-products;
  columns standardised on the training rows), per-variable partial R² (lags of one X variable added); share of steps with a change
  and lead/lag correlation of Δvip_t with ΔX_{t+k}, k = −3 … +3 (training rows); real-fault table and figure (Reference).
- Shared code (`main`): `setpoints=` of the residual detectors and charts also accepts a column tuple (`residual_based.exog`)
  + `tests/test_detector_residual_based.py::test_setpoint_subset`; 104 tests pass.
- Ablation: `evaluate` for S and MEWMA λ = 0.2 with `setpoints` = all / per-compartment exogenous / exogenous in all six / `()`,
  all six compartments, protocol seeds; pooled metrics as in the final comparison, against its 15 cached detectors. Reproduction:
  the "all" variants equal S and E-0.2 of EXP-2026-10-25-016 (PR-AUC identical).

### Results

**17a — classification** (partial R², 95 % week-bootstrap interval; 11 of 66 pairs constant in training):

| Set-point | Prior | feedback / exogenous / constant (of 6) | Largest partial R² |
|---|---|---|---|
| `t_heat_vip` | likely exogenous | 0 / 6 / 0 | 0.004 (TheAutomators) |
| `t_ventlee_vip`, `t_ventwind_vip` | feedback | 0 / 6 / 0 | 0.011 (TheAutomators, −0.002–0.025) |
| `t_rail_min_vip` | likely feedback | 0 / 4 / 2 | 0.009 (Reference, −0.008–0.016) |
| `t_grow_min_vip` | likely feedback | 0 / 4 / 2 | 0.001 |
| `co2_vip` | uncertain | **1** / 5 / 0 | **0.018 (Digilog, 0.011–0.029)** — Tair 0.011, CO₂ 0.005 |
| `dx_vip` | feedback | 0 / 4 / 2 | ≤ 0 |
| `assim_vip` | likely exogenous | 0 / 6 / 0 | 0.016 (Digilog, −0.056–0.082) |
| `scr_enrg_vip` | likely exogenous | 0 / 4 / 2 | 0.003 |
| `scr_blck_vip` | likely exogenous | 0 / 5 / 1 | 0.002 |
| `window_pos_lee_vip` | feedback | **1** / 3 / 2 | **0.042 (Automatoes, 0.025–0.059)** — Tair 0.032, RH 0.012 |

- **H-17a refuted** for every "feedback" / "likely feedback" set-point (feedback in ≤ 1 of 6 compartments); the "likely exogenous"
  part holds. Feedback cells: Automatoes `window_pos_lee_vip`, Digilog `co2_vip`.
- Descriptive: Δvip mostly peaks with or before the climate change (lag 0 … +3; a few weak negative-lag peaks, |r| ≤ 0.17);
  Automatoes window position: Tair r 0.12 at k = −2, −0.19 at k = +1 (rises before, falls after). Set-points change in 0–49 % of
  training steps (heating / vent temperatures most often).
- **Real faults (Reference, 4 events):** heating pipes and vents reacted to the faulty readings (PipeGrow 0 → 51 °C during the
  01-30 dropout); every set-point changed by exactly the same amount as in the same clock window on the day before and after.

**17b — ablation** (pooled; interval = cluster bootstrap for calibration, event bootstrap for detection; ★ = top group):

| Variant | test % (CI) | notif./day | real faults | I1 | I2 | in-band I2 | I3 | I4 | I5 |
|---|---|---|---|---|---|---|---|---|---|
| S-all (= S) | 1.23 (0.74–1.76) | 1.34 | 7 | 0.85 | 0.42 ★ | 0.33 ★ | 0.15 | 0.38 | 0.51 ★ |
| S-exo | 1.24 (0.74–1.78) | 1.34 | 7 | 0.85 | 0.39 ★ | 0.30 ★ | 0.14 | 0.36 | 0.51 ★ |
| S-exo6 | 1.44 (0.83–2.08) | 1.31 | 7 | 0.82 | 0.33 ★ | 0.24 ★ | 0.15 | 0.37 | 0.48 ★ |
| S-none | 0.84 (0.38–1.40) | 0.99 | 7 | 0.83 | 0.26 | 0.17 | 0.10 | 0.47 | 0.17 |
| E-0.2-all (= E-0.2) | 1.07 (0.48–1.76) | 0.27 | 7 | 0.42 | 0.41 ★ | 0.34 ★ | 0.24 ★ | 0.64 ★ | 0.50 ★ |
| **E-0.2-exo** | **1.08 (0.48–1.79)** | **0.27** | **7** | 0.41 | 0.39 ★ | 0.32 ★ | 0.23 ★ | 0.64 ★ | 0.49 ★ |
| E-0.2-exo6 | 1.62 (0.78–2.54) | 0.37 | 7 | 0.39 | 0.29 | 0.23 | 0.20 ★ | 0.62 ★ | 0.48 ★ |
| E-0.2-none | 0.83 (0.19–1.66) | 0.32 | 7 | 0.25 | 0.20 | 0.14 | 0.12 | 0.63 ★ | 0.19 |

Paired leakage upper bound, all − exo: S I2 +0.021 (0.008–0.034), in-band I2 +0.025 (0.011–0.045), other types ≈ 0;
E-0.2 I2 +0.019 (0.008–0.032), in-band I2 +0.025 (0.011–0.042), I3 +0.006 (0.000–0.015), others ≈ 0. Total set-point
contribution, all − none: I2 +0.16 / +0.20, I5 +0.33 / +0.31 (S / E-0.2), I3 +0.04 / +0.12; S I4 −0.10 (set-points hurt S on drifts).

**Decision rule:** E-0.2-exo is in the top group in all five categories where E-0.2 was, calibrated, 7/7 → **"stays in the
top group"**. H1 unchanged: in-band I2 excess E-0.2-exo 0.32 (0.26–0.37), S-exo 0.30 vs G −0.04.

### Interpretation

- The `*_vip` are realised set-point *curves* (schedules and ramps, partly weather-driven); the controller's feedback goes to the
  actuators, which D6/D13 already keep out of the context. The review's concern was right in kind but small in size: two
  feedback cells, worth ≈ +0.02 on correlation breaks.
- Dropping a set-point everywhere because it is feedback in one compartment (exo6) throws away exogenous information and costs
  more than the leakage — consistent with per-compartment models (D17).
- Limits: the response test is weak against a purely contemporaneous feedback (own lags carry it); the event check covers
  Reference only; the classification uses one season.

### Status & Summary

- **Completed.** 9 of 11 set-points are exogenous everywhere; `window_pos_lee_vip` (Automatoes) and `co2_vip` (Digilog) are feedback.
  E-0.2 with exogenous-only set-points stays in the top group on five of six categories; the leakage gain was ≈ +0.02 on I2.
- **D25** (approved 2026-10-26): the recommendation becomes E-0.2-exo (D23 stands with a note); S-exo replaces S in the robustness shortlist
  (next action 18); 17c (closed-loop injection) not run — the exogenous-only detectors have no feedback set-point to perturb.

### References

- `notebooks/00_protocol/04_setpoint_leakage.ipynb`, `src/greenhouse_ad/detectors/residual_based.py` (`exog`)
- Related: EXP-2026-10-25-001 (actuators react within the step, D13), EXP-2026-10-25-011 (set-points in the context),
  EXP-2026-10-25-013 (S), EXP-2026-10-25-016 (final comparison, D23).


<a id="exp-2026-10-26-004"></a>
## EXP-2026-10-26-004 — Robustness runs promised in `METHODOLOGY.md` §2.2: chronological split and cross-compartment transfer (next action 18)

```yaml
date: 2026-10-26
experiment_id: EXP-2026-10-26-004
status: completed
tags: [robustness, drift, chronological-split, transfer, H5, H6]
related: [EXP-2026-10-24-004, EXP-2026-10-25-004, EXP-2026-10-25-016, EXP-2026-10-26-003]
protocol: protocol-v1 (unchanged — both runs are declared in §2.2 as robustness experiments outside the main protocol)
```

### Objective

Run the two robustness experiments §2.2 promises and the review found missing: (a) **chronological split** — train on the past,
test on the following weeks; (b) **cross-compartment transfer** — fit on compartment A, evaluate on B.

**Shortlist (declared; one per family + baseline):** G (univariate Gaussian bands), M (Mahalanobis), Rc (context regression),
**S-exo**, **V-exo**, **E-0.2-exo** (static residual, VARX, MEWMA λ = 0.2, each with the exogenous set-points of its own
compartment, D25 — V-exo instead of the planned V because the D25 leakage argument applies to every detector conditioning on
set-points), AE-C (autoencoder on X + context, kept exactly as evaluated in method 08 — a black-box reference, with all
set-points).

**Harness (shared code, no protocol change):** `evaluate.load(..., split="chronological")` (`splits.chronological_split`:
first 60 % train, 20 % val, 20 % test, 1-day buffer; D18 fit mask still applies → train 2019-12-30 → 03-23, val 03-24 → 04-26,
test 04-26 → 05-29 UTC); `evaluate(..., fitted=det)` evaluates a detector fitted elsewhere. Everything else as in the final
comparison: σ and thresholds from the (chronological / A's) training rows, D19 injected copies with the protocol seeds, D22
interior check, α = 1 %, pooled intervals by (compartment, week) cluster bootstrap and by event bootstrap (B = 2000, seed 0).

**(a) Chronological split.** Outputs: pooled test false-alarm rate; weekly false-alarm rate over the test period (drift
curve); per-type detection excess (I1 harness, I2–I5 interior) next to the blocked-split values.
Expectation (EDA 03): every detector is miscalibrated (2–27 % at 1 % for univariate bands).
**H5 (declared):** context-conditioned models (Rc, S-exo, V-exo, E-0.2-exo) degrade less than the global ones (G, M), because
set-points and weather absorb the seasonal change. Operational: for each of the 4 × 2 (context, global) pairs, the paired
difference of pooled chronological test false-alarm rates (global − context, same rows; cluster bootstrap) has its 95 % interval
above 0. **Supported** if all 8 hold, **refuted** if none, otherwise partly supported (named pairs). Weekly-refit variant: not run
(a method choice, optional in the plan).

**(b) Cross-compartment transfer.** All 6 × 6 (A, B) pairs per detector; A's fitted detector (A's exogenous set-points, A's
validation for the validation-tail AE-C) evaluated on B's clean validation/test rows, B's injected copies (B's σ, protocol
seeds) and B's real faults; the diagonal must reproduce the main results. Outputs: 6 × 6 heatmaps of the test false-alarm rate
and of the mean detection excess (5 types).
**H6 (declared, open):** context models transfer better than global ones — open because the set-points encode each team's
strategy. Operational: over the 30 off-diagonal pairs, (i) the median calibration distance |log10(rate / 1 %)| (rate floored at
0.01 %) is smaller, and (ii) the median mean detection excess is larger, for each context model than for both G and M.
**Supported** if (i) and (ii) hold for all four context models, **refuted** if neither holds for any, otherwise partly.

### Operations

- Shared code (`main`, no protocol change): `evaluate.load(..., split="chronological")`, `evaluate(..., fitted=det)`,
  `features.FEEDBACK_SETPOINTS` / `exogenous_setpoints` (D25 as a constant) + tests (108 pass).
- `notebooks/10_robustness/01_chronological.ipynb`: the 7 detectors under the blocked and the chronological split (84 fits),
  pooled calibration, paired H5 differences, weekly drift curve, per-type excess, real faults; cache
  `data/processed/robustness_chronological.pkl`. Sensitivity without the wind-down block computed from the same cache.
- `notebooks/10_robustness/02_cross_compartment.ipynb`: 7 × 6 fits on A, 252 (A, B) evaluations, heatmaps, off-diagonal summary,
  H6; cache `data/processed/robustness_transfer.pkl`. Report: `reports/robustness/RESULTS.md`.

### Results

**(a) Chronological split** (pooled test false-alarm rate at α = 1 %, cluster interval):

| | G | M | Rc | S-exo | V-exo | E-0.2-exo | AE-C |
|---|---|---|---|---|---|---|---|
| blocked | 0.62 % | 0.51 | 0.84 | 1.24 | 0.92 | 1.08 | 0.76 |
| chronological | 23.6 (19.1–28.5) | 33.9 | 36.0 | 30.5 | **7.3 (5.6–9.2)** | **40.6 (32.4–49.4)** | 10.5 |
| w/o wind-down | 20.5 | 30.1 | 31.0 | 26.1 | 6.8 | 35.9 | 7.9 |

- Drift: weekly median rate 7–15 % (last week of April) → 48–73 % (last week of May) for the state models; V-exo 3–10 %.
- **H5: 2 of 8 pairs** (V-exo vs G +16 pp, vs M +27 pp) → formally *partly supported*, in substance **refuted** for the state
  models: Rc / S-exo / E-0.2-exo alarm more than G (−12 / −7 / −17 pp) and are not distinguishable from M.
- Detection collapses with calibration: interior excess I2 ≤ 0.16, I3 ≤ 0.04, I4 ≤ 0.06 (AE-C 0.22); I5 survives for S-exo 0.61
  and E-0.2-exo 0.56. Real faults 5–7 / 7.

**(b) Transfer** (30 off-diagonal pairs): median test rate V-exo 1.5 % (15 pairs within 0.5–2 %), G 1.6 %, M 2.5 %, Rc 10.9 %,
S-exo 32 %, E-0.2-exo 37 %, AE-C 35 %; median mean detection excess Rc 0.23, M 0.21, S-exo 0.18, G 0.18, V-exo 0.15, E-0.2-exo
0.13, AE-C 0.11. Diagonal identical to the blocked run. **H6: partly supported** — (i) only V-exo, (ii) only Rc; S-exo and
E-0.2-exo neither.

### Negative Results

- H5 refuted for the state models: conditioning on set-points and weather makes the detectors *more* sensitive to drift, not less.
- The recommended detector E-0.2-exo is the least robust of the shortlist in both runs (chronological 40.6 %, transfer median
  37 %).

### Interpretation

- Under the blocked split the detectors interpolate within one season and one compartment; here they extrapolate. The context
  → climate relation shifts with the season and differs between teams; models with narrow residuals leave them fastest. The
  one-step innovation (V-exo) is robust because it only judges the next step, and blind to persistent states for the same reason.
- The main-protocol ranking and D23/D25 stand for their scope — detectors fitted on data representative of the period they
  monitor. They do not support deploying a model trained on past weeks or on another compartment without refitting.

### Status & Summary

- **Completed.** H5 refuted for the state models (formally partly supported via V-exo); H6 partly supported, not for E-0.2-exo.
  Robustness: V-exo best in both runs, G and M next, S-exo and E-0.2-exo last; AE-C (better under drift) and Rc (better under
  transfer) in between.
- **D26** (approved 2026-10-26): keep the D23/D25 recommendation with an explicit scope (per compartment, refitted on representative data);
  record H5/H6 verdicts in `PROJECT.md`; weekly-refit variant → future work (`PROJECT.md` §11.4).

### References

- `reports/robustness/RESULTS.md`, `notebooks/10_robustness/`, `src/greenhouse_ad/evaluate.py`
- Related: EXP-2026-10-24-004 (EDA 03: chronological split 2–27 %), EXP-2026-10-25-004 (EDA 08: borrowed models 0.07–28 %),
  EXP-2026-10-25-016, EXP-2026-10-26-003.


<a id="exp-2026-10-26-005"></a>
## EXP-2026-10-26-005 — Selection stability of the recommended detector (review issue 2, next action 19b)

```yaml
date: 2026-10-26
experiment_id: EXP-2026-10-26-005
status: completed
tags: [selection, bootstrap, D23, D25, winner's-curse]
related: [EXP-2026-10-25-016, EXP-2026-10-26-003]
protocol: protocol-v1 (re-analysis of cached results; no new fits)
```

### Objective

E-0.2 (D23) was selected after seeing the test results of 15 candidates; the declared primary of method 07 was E (λ = 0.05).
Validation could not be used for selection (wind-down, D15). Question: would the same selection rule pick the same detector if
the test data had come out differently? (19c — a confirmatory test on unseen data — is kept as a perspective, user decision
2026-10-26.)

**Selection rule R (the rule D23 applied, written down before resampling):**
1. *Eligible*: the pooled test false-alarm rate's 95 % interval contains or lies below α = 1 % (lower bound ≤ 1 %), and ≥ 6 of the
   7 real faults are detected.
2. *Top group* per category (I1 harness excess; I2, in-band I2, I3, I4, I5 interior excess): every candidate whose 95 % interval
   upper bound ≥ the best candidate's lower bound — computed over **all** candidates, eligible or not (as in the final comparison).
3. *Select* the eligible candidate in the most top groups; ties → fewer notifications per day (point estimate).

**Bootstrap.** B = 2000 replicates, seed 0, each resampling with replacement — paired across detectors — (a) the (compartment,
week) clusters of the clean test rows, (b) the injected events within each category (same events for every detector: same
injections), (c) the 7 real-fault events. Inside a replicate the intervals of steps 1–2 use the normal approximation (mean ±
1.96 se; cluster-ratio se for the rate) instead of a nested bootstrap; checked first on the original data against the percentile
intervals of the final comparison (same eligibility and top groups expected).

**Candidate sets.** (A) the 15 candidates of the final comparison (the set D23 was chosen from); (B) the same with S, E-0.2
replaced by S-exo, E-0.2-exo (D25; K-SE unchanged).

**Hypothesis H-19b (falsifiable):** the selection is **stable** — E-0.2 (set A) and E-0.2-exo (set B) are selected in ≥ 70 % of
replicates. **Unstable** if < 50 %; in between, moderately stable. Prediction: stable — E-0.2 led with 5 top groups against 3
(S, K-SE), and E (λ = 0.05) is ineligible (4/7 real faults).

### Operations

- `notebooks/09_final-comparison/02_selection_stability.ipynb`: paired matrices from the caches — alarm sums per (compartment,
  week) cluster of the clean test rows (24 clusters), the 7 real faults, per-event excess per type (I1 480, I2 474, I3 480,
  I4 321, I5 162 events with a valid measure, identical for all 17 detectors); rule R on the original data, normal-approximation
  check, 2000 replicates for sets A and B.

### Results

- **Original data:** rule R selects E-0.2 (set A) and E-0.2-exo (set B): eligible, 5 top groups; S and K-SE 3, E 2 (ineligible,
  4/7), V / Ra / K-VE / K-SVE 1. Normal-approximation top groups = percentile top groups in all six categories.
- **Bootstrap (B = 2000):**

| Selected | set A | set B |
|---|---|---|
| E-0.2 / E-0.2-exo | **98.2 %** | **98.0 %** |
| K-SE | 1.5 % | 1.6 % |
| V | 0.2 % | 0.2 % |

  E-0.2 in 5 top groups in every replicate (5–95 %: 5–5); eligible in 98.3 % — its losses come from resampled real faults
  (< 6/7), not from detection. S / K-SE median 3 top groups (5–95 %: 3–4 / 1–4); E eligible in 10.8 %.
- **H-19b supported:** stable (≥ 70 %) for both sets.

### Interpretation

- The choice of E-0.2 among the 15 candidates is robust to which test weeks, events and real faults were drawn: no competitor
  comes close to its five top groups. The selection-on-test concern is therefore about the *levels* reported for E-0.2 (winner's
  curse), not about the *choice* within this data set.
- What remains untested is the choice on unseen data (19c, a perspective, D27).

### Status & Summary

- **Completed.** Selection stable: 98.2 % (E-0.2) / 98.0 % (E-0.2-exo). 19a done alongside (selection stated in D23,
  `reports/final-comparison/RESULTS.md`, `PROJECT.md` §11.2). 19c kept as a perspective by user decision (D27).

### References

- `notebooks/09_final-comparison/02_selection_stability.ipynb`; caches `data/processed/final_comparison.pkl`,
  `data/processed/setpoint_leakage.pkl`
- Related: EXP-2026-10-25-016 (final comparison, D23), EXP-2026-10-26-003 (D25).


<a id="exp-2026-10-26-006"></a>
## EXP-2026-10-26-006 — Walk-forward evaluation: weekly refit on past data only (deployment estimate, H7)

```yaml
date: 2026-10-26
experiment_id: EXP-2026-10-26-006
status: completed
tags: [robustness, deployment, walk-forward, refit, H7]
related: [EXP-2026-10-26-004, EXP-2026-10-25-016, EXP-2026-10-26-003, EXP-2026-10-26-005]
protocol: protocol-v1 (unchanged — a robustness run outside the main protocol, METHODOLOGY.md §2.2)
```

### Context

The blocked split (D10) fits on weeks that lie *after* the test weeks — within-season interpolation; the chronological run
(EXP-2026-10-26-004) never refits — extrapolation, 7–41 % false alarms at α = 1 %. D26 limits the recommendation to detectors
"refitted as season and strategy move", which no experiment has tested. This entry measures it.

### Objective

Design D28, written here and in `PROGRESS.md` **before any run**:

- **Refit:** weekly, at the start of each 7-day block (`splits.block_number`), from block 4 (2020-01-12 23:00 UTC: first block
  with ≥ 13 days of fit-mask history after the start-up weeks, D18) to the last block; each week's model is fitted on the
  fit-mask rows of the trailing **4 weeks** (primary), no gap. Also reported, not used to select: 2 weeks, 8 weeks, expanding.
- **Scoring:** each week is scored by its own model, starting 1 day earlier (chart / lag warm-up); score = detector score /
  `threshold(0.01)`, alarm = ratio > 1; α = 1 % only.
- **Context:** set-points quasi-constant in a window (one value on ≥ 99 % of the fit rows) are dropped from that week's model
  (a constant column is collinear with the intercept; a later step in it would create a spurious prediction jump).
- **Evaluation:** `evaluate(..., fitted=walk_forward_detector)` on the protocol data: same test weeks, injected copies, seeds,
  interior check (D22); pooled intervals as in the final comparison. Calibration on the protocol test weeks (paired with blocked)
  and on all clean scored weeks (deployment number). Real faults: 4 of 7 scoreable (28–31 January); the December and
  8 January events precede the first model and are reported as not scoreable.
- **Shortlist:** G, M, Rc, S-exo, V-exo, E-0.2-exo (all four windows); AE-C on the 4-week window only, with its training tail
  (walk-forward has no validation set).

**H7 (falsifiable):** with the 4-week window, E-0.2-exo (i) is calibrated — pooled 95 % interval lower bound ≤ 1 % — and
(ii) is in the shortlist's top group (rule R step 2, EXP-2026-10-26-005) in ≥ 4 of the 6 categories (I1, I2, in-band I2, I3,
I4, I5). Refuted if either fails.

*Clarification added before the run:* (i) is evaluated on the protocol test weeks (the rows rule R uses, cluster bootstrap over
compartment × week); the false-alarm rate over all clean scored weeks is reported next to it as the deployment number. The top
group of (ii) uses the event-bootstrap percentile intervals of the final comparison, over the 7 shortlisted detectors at 4 weeks.

**Decision rule (declared):** H7 holds → the headline becomes "refitted weekly: calibrated, N notifications a week";
E-0.2-exo fails but another shortlisted detector passes (i) and (ii) → the recommendation moves to it (revision of D23);
no detector calibrated → negative headline, V-exo named as the robust change detector. Outcome recorded as D29.

### Operations

- New shared code (robustness run, no protocol change): `src/greenhouse_ad/walkforward.py` — `WalkForward` (implements the
  `Detector` protocol: one model per 7-day block from `FIRST_BLOCK` = 4, fitted on the trailing window of the rows it is given,
  score = model score / model `threshold(α)`, `threshold(α)` = 1, 1-day warm-up, rows before block 4 unscored) and
  `quasi_constant` (≥ 99 % one value); `tests/test_walkforward.py` (past-only windows, ratio score, no score before block 4,
  quasi-constant set-points dropped). `detectors/benchmarks.py`: `_Benchmark` gains `setpoints=` (default `True`, unchanged
  behaviour) so the walk-forward filter applies to AE-C; test added. Suite: 112 pass.
- `notebooks/10_robustness/03_walk_forward.ipynb`: per compartment, `WalkForward(make, weeks).fit(X[fit_mask], C[fit_mask])` over
  the whole season (D18 mask), then `evaluate(None, load(c), alphas=(0.01,), fitted=wf)` — blocked protocol data, so test weeks,
  injected copies, seeds and interior check are those of `protocol-v1`. Windows 4 w (primary), 2 w, 8 w, expanding; AE-C on 4 w
  only (`tail="training"`, all set-points minus the quasi-constant ones, as method 08 used all set-points). Blocked reference:
  the blocked part of `data/processed/robustness_chronological.pkl` (EXP-2026-10-26-004). Cache
  `data/processed/walk_forward.pkl`, progress log `walk_forward.log`.
- Pooled metrics as in the final comparison: false-alarm rate with (compartment × week) cluster bootstrap on the protocol test
  weeks and on all clean scored weeks (block ≥ 4); per-type excess (I1 harness, I2–I5 interior) with event bootstrap
  (B = 2000, seed 0); top groups over the 7 shortlisted detectors; Reference real faults with start ≥ block 4.
- Execution: the notebook was executed in a cloud workspace (2 CPUs, Python 3.12 from the same `uv.lock`) on copies of the
  repository code and of the 7 climate/weather CSV files, because runs longer than 3 minutes cannot be kept alive on the local
  machine; the executed notebook and its cache were copied back.

### Results

- **Calibration (α = 1 %, protocol test weeks, 4 w):** G 1.91 % (0.94–3.15), M 3.39, Rc 3.05, S-exo 3.83, V-exo 1.49 (1.12–1.87),
  **E-0.2-exo 7.49 (4.54–10.77)**, AE-C 6.85; all clean scored weeks: 1.93 (V-exo) – 10.15 % (AE-C), E-0.2-exo 8.60 %,
  1.57 notifications/day (blocked 0.27). Chronological for comparison: 7.3–40.6 %. Only G's interval reaches 1 %.
- **Windows (test weeks, 2 w / 4 w / 8 w / expanding):** E-0.2-exo 9.93 / 7.49 / 6.17 / 5.24 %; Rc 4.69 → 2.08; S-exo 5.45 → 2.54;
  V-exo 1.49–1.73; G 1.30 → 3.77, M 3.09 → 5.24 — longer history helps the context models, hurts the global ones.
- **Detection (interior excess, blocked → 4 w):** E-0.2-exo I2 0.39 → 0.48, in-band I2 0.32 → 0.43, I3 0.23 → 0.20, I4 0.64 → 0.35,
  I5 0.49 → 0.62, I1 0.41 → 0.54; S-exo similar (I4 0.36 → 0.18); AE-C I2 0.13 → 0.43, I5 0.15 → 0.69, I4 0.46 → 0.12.
  Top groups (4 w, 7 detectors): E-0.2-exo 5 (not I1), S-exo 5 (not I4), Rc 4, AE-C 4, G / M / V-exo 1.
- **Real faults:** 4 of 4 scoreable detected by every detector. **Attribution:** 0.73–0.82 (blocked 0.86–0.91).
- **Weekly curve (E-0.2-exo, median over compartments):** 0.3–1.6 % in February, up to 15 % (weeks of 19 January, 17 May);
  median weekly rate per compartment 4.8–6.4 %; the worst 3 weeks hold 32–55 % of the alarms.
- **Exploratory diagnostic (added after the verdict, notebook §7):** the out-of-sample 99th percentile of the E-0.2-exo score ratio
  is at the saturation cap of the training-tail score (1.95 = log10(n + 1) / 2) in 4 of 6 compartments, 1.50–1.60 in the other
  two — next week's 1 % quantile lies beyond the largest in-window training score.

### Interpretation

- Weekly refitting removes most of the chronological collapse (E-0.2-exo 40.6 → 7.5 %) but not the calibration gap. The threshold
  is read from the residual tail of the same rows the model was fitted on; residuals one week ahead are wider. The blocked split
  hid this because its training weeks surround the test weeks.
- The detection profile survives — E-0.2-exo and S-exo remain the broadest detectors, and correlation breaks and context swaps are
  detected better by models fitted on the last four weeks; slow drifts are detected about half as well.
- Deployment needs thresholds from out-of-sample scores (e.g. the previous weeks' walk-forward scores) — a method change, not run.

### Negative Results

- **H7 refuted:** (i) fails (7.49 %, interval 4.54–10.77 % above 1 %), (ii) holds (5 top groups).
- The declared decision rule did not cover the observed case: no detector passes (i) and (ii), but one (G) passes (i) alone with a
  single top group — so neither "the recommendation moves" nor "no detector calibrated" applies literally. Outcome left to D29
  (proposed, not yet approved).

### Status & Summary

- **Completed (run and analysis); D29 pending.** Under a deployable weekly refit no shortlisted detector is both calibrated and
  broad; E-0.2-exo keeps its detection profile at ≈ 7.5× the nominal false-alarm rate.

### References

- `notebooks/10_robustness/03_walk_forward.ipynb`, `reports/robustness/RESULTS.md` §(c), `src/greenhouse_ad/walkforward.py`;
  cache `data/processed/walk_forward.pkl` (+ `walk_forward.log`).
- Related: EXP-2026-10-26-004 (chronological, transfer), EXP-2026-10-25-016 (final comparison), EXP-2026-10-26-005 (rule R).


<a id="exp-2026-10-26-007"></a>
## EXP-2026-10-26-007 — Out-of-sample thresholds for the weekly-refit detectors (H8)

```yaml
date: 2026-10-26
experiment_id: EXP-2026-10-26-007
status: completed
tags: [robustness, deployment, walk-forward, thresholds, calibration, H8]
related: [EXP-2026-10-26-006, EXP-2026-10-26-005, EXP-2026-10-25-016]
protocol: protocol-v1 (unchanged — robustness run outside the main protocol, METHODOLOGY.md §2.2)
```

### Context

EXP-2026-10-26-006 (D28): with weekly refit on the trailing 4 weeks, E-0.2-exo keeps its detection profile but alarms 7.49 % at
α = 1 %; its training-tail threshold saturates out of sample in 4 of 6 compartments — the 1 % level of next week lies beyond the
largest in-window training value. D29: option A — test thresholds taken from out-of-sample statistics.

### Objective

Design D31, written here and in `PROGRESS.md` **before any run**:

- **Models:** the D28 week models (trailing 4 weeks, fit mask, quasi-constant set-points dropped, 1-day warm-up).
- **Statistic:** each model's raw statistic — D² (M, S-exo, V-exo, Rc), chart T² (E-0.2-exo), the analytic Gaussian score (G).
  The capped training-tail p-value of D28 cannot be recalibrated where it saturates.
- **Threshold of week b:** τ_b = (1 − α) quantile, α = 1 %, of the out-of-sample statistics of the clean (unflagged) rows of the
  trailing **4 previous weeks** — each week scored by its own past-only model; at least 2 weeks → first recalibrated week =
  block 6 (2020-01-26 23:00 UTC). Score = statistic / τ_b, alarm = score > 1. Sensitivity: trailing 2 weeks; all previous weeks
  (min 2).
- **Shortlist:** G, M, Rc, S-exo, V-exo, E-0.2-exo (AE-C dropped: a benchmark, ≈ 70 s per refit).
- **Evaluation:** `evaluate(..., fitted=…)` on the protocol data, then restricted to what is scored — protocol test weeks 9, 14, 19
  and injected events starting at or after block 6; the 4 real faults of 28–31 January. Blocked and D28 walk-forward re-reported
  on the same weeks and events (paired).

**H8 (falsifiable):** E-0.2-exo with out-of-sample thresholds (i) is calibrated — pooled 95 % interval lower bound ≤ 1 % on test
weeks 9/14/19 (cluster bootstrap, compartment × week) — and (ii) is in the top group of the 6 recalibrated detectors (event
bootstrap, rule R step 2) in ≥ 4 of 6 categories. Refuted if either fails.

**Decision rule (declared, complete):** H8 holds → headline "deployable with weekly refit and out-of-sample thresholds",
recommendation E-0.2-exo with them; H8 fails but another recalibrated detector passes (i) and (ii) → that detector is the
deployment recommendation, E-0.2-exo reported as the broadest detector with its false-alarm rate; no recalibrated detector passes
both → negative headline (D29 option B). Outcome: D32.

### Operations

- `src/greenhouse_ad/walkforward.py`: `raw_statistic` (detector `statistic` when present, else `score`) and
  `OutOfSampleThreshold` (wraps a fitted `WalkForward`; `calibrate_out_of_sample(X, C, clean)` sets τ_b from the clean rows of the
  trailing previous weeks, each scored by its own week model; `score` = statistic / τ_b; `threshold(α)` = 1; `explain` = week-model
  contributions on weeks with a threshold). Test `test_out_of_sample_threshold_uses_past_weeks_only` (thresholds from block 6,
  τ_b = 99th percentile of blocks b − 4 … b − 1, score ratio, no score before block 6). Suite: 113 pass.
- `notebooks/10_robustness/04_oos_thresholds.ipynb`: per compartment and detector, one `WalkForward(make, 4)` fit on the D18
  fit-mask rows, its statistic computed once, three threshold variants (4 previous weeks — primary, 2, all), each evaluated with
  `evaluate(None, load(c), alphas=(0.01,), fitted=…)`. Restriction to scored rows/events (test weeks 9/14/19, events from block 6,
  real faults from 28 January) applied in the analysis to every setting — blocked (`robustness_chronological.pkl`), D28 walk-forward
  (`walk_forward.pkl`) and the three out-of-sample variants. Cache `data/processed/oos_thresholds.pkl`, log `oos_thresholds.log`.
- Executed in the cloud workspace with the same `uv.lock` (as EXP-2026-10-26-006); notebook and cache copied back.

### Results

- **Calibration, test weeks 9/14/19 (α = 1 %), out-of-sample 4 w:** G 0.60 %, M 0.52, Rc 0.58, S-exo 1.00, V-exo 0.69,
  **E-0.2-exo 1.73 (0.62–3.08)** — training tail (D28) on the same weeks: 1.24–6.18 % (E-0.2-exo 6.18); blocked: 0.25–1.18 %.
  2 previous weeks: 0.85–2.90 %; all previous weeks: 0.26–0.88 % (E-0.2-exo 0.88, 0.13–1.83).
- **All clean scored weeks from block 6:** 1.17 (V-exo) – 2.69 % (E-0.2-exo, 1.73–3.98; 0.46 notifications/day). E-0.2-exo
  median weekly rate ≈ 0 % in February, 2.9 % (week of 1 March), 2.3–5.4 % in May.
- **Detection (events from block 6), E-0.2-exo blocked / training tail / out-of-sample:** I1 0.41 / 0.57 / 0.36, I2 0.38 / 0.49 /
  0.33, in-band I2 0.33 / 0.45 / 0.31, I3 0.24 / 0.23 / 0.22, I4 0.67 / 0.38 / 0.51, I5 0.56 / 0.67 / 0.42. Top groups (6 recalibrated
  detectors): E-0.2-exo 5, S-exo 5, Rc 4, G / M / V-exo 1. Attribution 0.81–0.90.
- **Real faults (4 scoreable):** E-0.2-exo 0/4, S-exo 0/4, G 2/4, M 2/4, Rc 4/4, V-exo 4/4 (all 4/4 under blocked and training tail).
- **Exploratory diagnostic (added after the verdict, notebook §6):** Reference τ = 4,061 (block 6), 1,464 (block 7) vs 20–40 in
  normal weeks, set by the week of 19 January (99th percentile 6,238; 18 the week before); fault statistics 65–312. Same inflation in
  IUACAAS (≈ 329, blocks 9–12) and Digilog (100–169, last blocks).

### Interpretation

- The D28 calibration gap is a threshold problem: thresholds from past out-of-sample statistics bring the weekly-refit models to
  near nominal on the test weeks at a modest detection cost.
- Remaining: (a) over all weeks 1.2–2.7 % (strategy-change weeks); (b) the 4-week quantile is not robust to one bad week — it raises
  the threshold for the following weeks and, in Reference, hides all four real faults from E-0.2-exo and S-exo.

### Negative Results

- Real faults were not part of H8 (unlike rule R's eligibility, ≥ 6/7). Under the declared criteria H8 is supported, but the
  recommended detector misses the 4 scoreable real faults with these thresholds.

### Status & Summary

- **Completed; H8 supported as declared; D32 pending** (the real-fault miss and the all-weeks rate are caveats the declared rule
  does not weigh).

