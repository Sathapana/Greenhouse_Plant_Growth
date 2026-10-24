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
