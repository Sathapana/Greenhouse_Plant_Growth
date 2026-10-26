# Data dictionary — Autonomous Greenhouse Challenge, 2nd edition (WUR, 2019)

> Source of definitions and units: `data/raw/ReadMe.pdf` (shipped with the dataset; copy used: Kaggle mirror, `PROJECT.md` §4.1).
> Facts about coverage and quality: `notebooks/00_eda/01_data_inventory.ipynb` (2026-10-24).
> **Role** column = proposal for this project (`X` monitored · `C` context · `chk` cross-check only · `—` not used). Final roles are decided after EDA steps 5–6.

## 1. Files

| File | Granularity | Rows (Reference) | Span | Use |
|------|-------------|------------------|------|-----|
| `<comp>/GreenhouseClimate.csv` | 5 min | 47,809 | 2019-12-16 → 2020-05-30 | **core** |
| `Weather/Weather.csv` | 5 min | 47,809 | same grid | **context** |
| `<comp>/GrodanSens.csv` | 5 min | 47,809 | same grid (starts with NaN) | optional (root zone) |
| `<comp>/Resources.csv` | daily | 166 | 2019-12-16 → 2020-05-29 | — |
| `<comp>/CropParameters.csv` | weekly | 23 | 2019-12-24 → 2020-05-27 | — (possible outcome link) |
| `<comp>/Production.csv` | harvest dates | 24 | contains a 2019-02-14 date → entry error | — |
| `<comp>/LabAnalysis.csv` | bi-weekly | 10 | 2020-01-06 → 2020-05-12 | — |
| `<comp>/TomQuality.csv` | bi-weekly | 8 | time column malformed (parses to 1900), tab in header | — |
| `ReadMe.pdf`, `Economics.pdf` | — | — | — | documentation |

## 2. Compartments

| Folder | Operator |
|--------|----------|
| `Reference` | Dutch commercial growers (manual control) |
| `AICU`, `Automatoes`, `Digilog`, `IUACAAS`, `TheAutomators` | AI teams |

Each compartment: 96 m² total, 62.5 m² growing area; crop: cherry tomato. The ReadMe says "5 compartments"; the sixth folder is the Reference.

## 3. Time index

- Excel serial date, 5 decimals (≈ ±0.4 s) → rounded to the 5-min grid by `greenhouse_ad.io`.
- Regular grid, no duplicates, no gaps in the index; identical in all files.
- **Clock: CET (UTC+1) until the outage of 2020-03-30 06:30–07:45, CEST (UTC+2) after it** (solar-noon fit, EDA 02). The missing hour is hidden inside that 16-row outage; the NaN block of 2020-03-29 01:50–02:55 is a plain outage (data around it are still CET).
- `greenhouse_ad.clean.to_utc` converts to a regular **UTC** grid: 2019-12-15 23:00 → 2020-05-29 22:00, 47,797 rows, index `time_utc`.

## 4. `GreenhouseClimate.csv`

### 4.1 Measured climate state

| Column | Description | Unit | Type | Role |
|--------|-------------|------|------|------|
| `Tair` | Air temperature | °C | raw | **X** |
| `Rhair` | Relative humidity | % | raw | **X** |
| `CO2air` | CO₂ concentration | ppm | raw | **X** |
| `HumDef` | Humidity deficit | g/m³ | raw (process computer) | **chk** — = `physics.humidity_deficit(Tair, Rhair)` to rounding (≤ 0.07 g/m³) in the AI compartments; disagreement → `humdef_mismatch` (EDA 05) |
| `PipeLow` | Rail-pipe temperature (lower heating circuit) | °C | raw | **C** (EDA 05, Q7: controller output, reacts to Tair) · **0 = circuit off** (27–82 % of rows; next value ≥ 9 °C) |
| `PipeGrow` | Crop-pipe temperature (growth circuit) | °C | raw | **C** (EDA 05, Q7) · **0 = circuit off** (33–96 % of rows) |

### 4.2 Actuators / status

| Column | Description | Unit | Type | Role |
|--------|-------------|------|------|------|
| `AssimLight` | HPS lamps status | % (0/100; AICU also 50) | raw | **C** (regime) |
| `VentLee`, `Ventwind` | Leeward / windward vent opening | % 0–100 | raw | **C** |
| `EnScr` | Energy curtain opening | % 0–100 | raw | **C** |
| `BlackScr` | Blackout curtain opening | % 0–100 | raw | **C** |
| `co2_dos` | CO₂ dosing | kg/(ha·h) | processed (calibrated monthly) | **C** |

### 4.3 Computed light

| Column | Description | Unit | Type | Role |
|--------|-------------|------|------|------|
| `Tot_PAR` | Total inside PAR (sun + HPS + LED) | µmol/(m²·s) | **processed** — from outdoor PAR × cover (0.5) × screens (0.75 / 0.02) + lamps | **C** · lamp part is also 0 on `led_nan_artifact` rows (night: 0 instead of ≈ 197) → use `qc_Tot_PAR_Lamps` for both |
| `Tot_PAR_Lamps` | PAR from HPS + LED | µmol/(m²·s) | **processed** — HPS 100, LED channels at max | **C** · = 0 with lamps on ⇔ all LED intensities NaN (computation artefact, 5 of 6 compartments) → `led_nan_artifact` |

### 4.4 Set-points

- `*_sp` = requested set-points — **sparse** (event-logged; e.g. AICU 58–98 % NaN) → `—`.
- `*_vip` = realised set-points — complete → **C** (`features.SETPOINT_COLS`; `water_sup_intervals_vip_min` is irrigation → `—`): `co2_vip`, `dx_vip`, `t_heat_vip`, `t_ventlee_vip`, `t_ventwind_vip`, `t_rail_min_vip`, `t_grow_min_vip`, `assim_vip`, `scr_enrg_vip`, `scr_blck_vip`, `window_pos_lee_vip`, `water_sup_intervals_vip_min`.
- `int_{blue,red,farred,white}_vip` (LED intensity, 0–1000): NaN when HPS lamps are off (LEDs only usable with HPS on) → filled with 0 when `AssimLight = 0` by `clean.clean_climate`. Not in `features.context` (summarised by `Tot_PAR_Lamps`).

### 4.5 Irrigation / drain

`EC_drain_PC` (dS/m), `pH_drain_PC`, `water_sup` (min, cumulative per day), `Cum_irr` (L/m², cumulative per day) → `—` (root-zone, not micro-climate).

## 5. `Weather.csv` (role **C** for all)

| Column | Description | Unit |
|--------|-------------|------|
| `Tout` | Outside temperature | °C |
| `Rhout` | Outside relative humidity | % |
| `AbsHumOut` | Outside absolute humidity | g/m³ |
| `Iglob` | Global solar radiation | W/m² |
| `PARout` | Outside PAR | µmol/(m²·s) |
| `Pyrgeo` | Pyrgeometer heat emission | W/m² |
| `RadSum` | Radiation sum | J/cm² |
| `Windsp` | Wind speed | m/s |
| `Winddir` | Wind direction | compass [0–128] |
| `Rain` | Rain status | 1 = rain, 0 = dry (raw has float noise, e.g. 0.9999999; rounded by `clean.clean_weather`) |

## 6. Data-quality flags (step 1)

| Flag | Where | Count | Interpretation |
|------|-------|-------|----------------|
| Missing key variables | all compartments, same timestamps | 71 rows (first 2020-02-25 08:35) | central logging outage |
| `Rhair ≤ 0 %` | Reference | 3 | sensor fault |
| `CO2air < 300 ppm` (min −499) | Reference 9, Digilog 35 | 44 | sensor fault |
| `Tair < 5 °C` (min −1.0) | Reference | 2 | sensor fault |
| `CO2air ≥ 2000 ppm` | AICU | 14 | possible sensor ceiling or deliberate dosing — check |
| `Tair > 35 °C` | Automatoes 334, Digilog 97, IUACAAS 92, TheAutomators 7 | — | strategy or fault — check against vents / weather |
| `AssimLight = 100` & `Tot_PAR_Lamps ≈ 0` | Reference | 828 | status/computation inconsistency — check |

## 7. Cleaning rules (step 2 — `src/greenhouse_ad/clean.py`)

Step-1 flags resolved in `notebooks/00_eda/02_data_quality.ipynb`. Values are never changed; each monitored
variable gets a reason (`qc_reasons`) and a boolean `qc_<var>` (`add_qc_flags`). Counts on the UTC grid.

| Reason | Rule | Kind | Counts |
|--------|------|------|--------|
| `missing` | NaN in raw file | — | 59 rows, all compartments (25 Feb 40 · 29 Mar 14 · 30 Mar 4 · last row 1) |
| `out_of_range` | Rhair ∉ (0, 100] · CO2air ≤ 0 (−499 = error code) · Tair ∉ [0, 50] | **hard fault** | Reference: Tair 1, Rhair 3, CO2air 2 |
| `glitch` | \|x − centred 7-step median\| > 5 °C (Tair) / 25 % (Rhair) ≈ p99.99 of pooled \|5-min steps\| | **hard fault** | Reference: Tair 10, Rhair 2 |
| `humdef_mismatch` | \|HumDef − `humidity_deficit`(Tair, Rhair)\| > 0.5 g/m³ (≈ 7× the largest rounding residual in the AI compartments) — on Tair and Rhair; added in EDA 05 (D14) | **hard fault** | Reference: Tair 63, Rhair 61 (2019-12-16, 2020-01-08); none elsewhere |
| `halo` | ±2 steps around any hard fault, on all of Tair/Rhair/CO2air | hard fault (context) | Reference: Tair 35, Rhair 43, CO2air 107 |
| `ceiling` | CO2air ≥ 2000 ppm (sensor maximum) | censored | AICU 14 |
| `co2_spike` | one-sample CO2 excursion > 500 ppm from centred median | suspect — all upward, during CO₂ dosing: dosing plumes at the sensor (EDA 05, Q12) | AICU 61, Automatoes 6, IUACAAS 4 |
| `led_nan_artifact` | `Tot_PAR_Lamps` < 1 while lamps on and all LEDs NaN | derived-variable artefact | Ref 828, AICU 772, Automatoes 605, Digilog 788, IUACAAS 450 |

**Not flagged** (step-1 candidates that turned out to be real behaviour):
- `CO2air < 300 ppm` above 0 — crop uptake with closed vents and no dosing (Digilog May, ≥ 257 ppm; Reference 1 Feb ≈ 290 ppm).
- `Tair > 35 °C` — May strategy under strong sun with a ≈ 35 °C vent set-point; no abnormal steps.
- Large monotone Tair steps — e.g. Reference drops ≈ 10 °C every evening at 18:05 (scheduled), vent openings.
- Automatoes CO₂ ≈ 950–1070 ppm, 2020-01-21 12:30 → 01-27 14:05 UTC — CO₂-enrichment trial: requested set-point `co2_sp`
  raised 700 → 1000 ppm, CO2air tracks `co2_vip` with the usual offset; rejected as outlying by the robust MCD (method 03), not
  a fault (`notebooks/00_protocol/02_automatoes_co2_week.ipynb`, D20).

**Real-fault events (Reference only):** 7 events, 109 rows incl. halo, 2019-12-16 → 2020-01-31 (UTC; EDA 05, with `humdef_mismatch`):
12-16 10:55–11:15 (HumDef mismatch), 12-16 12:50–14:40 (HumDef mismatch + Rhair), 01-08 07:40–11:35 (Tair ramp to 34 °C that the
controller did not act on + Rhair; Q11), 01-28 19:35 (Tair oscillation), 01-30 19:05 (Tair dropout to −1 °C; heating pipe reacts 32 → 67 °C),
01-30 23:40 (Tair), 01-31 10:30 (Rhair + CO2air −499). Before EDA 05: 6 events, 43 rows.
