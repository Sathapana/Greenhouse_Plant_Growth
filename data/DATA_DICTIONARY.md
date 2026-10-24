# Data dictionary — Autonomous Greenhouse Challenge, 2nd edition (WUR, 2019)

> Source of definitions and units: `data/raw/ReadMe.pdf` (shipped with the archive).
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
- **Local time with daylight saving**: the radiation-weighted mean hour jumps ≈ +1 h between 2020-03-29 and 2020-03-30, without a gap in the grid. Exact switch point and correction → EDA step 2.

## 4. `GreenhouseClimate.csv`

### 4.1 Measured climate state

| Column | Description | Unit | Type | Role |
|--------|-------------|------|------|------|
| `Tair` | Air temperature | °C | raw | **X** |
| `Rhair` | Relative humidity | % | raw | **X** |
| `CO2air` | CO₂ concentration | ppm | raw | **X** |
| `HumDef` | Humidity deficit | g/m³ | raw (process computer) | **chk** — ≈ f(Tair, Rhair): r = 0.9975, residual sd 0.22 g/m³ |
| `PipeLow` | Rail-pipe temperature (lower heating circuit) | °C | raw | X or C — decide in step 5 |
| `PipeGrow` | Crop-pipe temperature (growth circuit) | °C | raw | X or C — decide in step 5 |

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
| `Tot_PAR` | Total inside PAR (sun + HPS + LED) | µmol/(m²·s) | **processed** — from outdoor PAR × cover (0.5) × screens (0.75 / 0.02) + lamps | **C** |
| `Tot_PAR_Lamps` | PAR from HPS + LED | µmol/(m²·s) | **processed** — HPS 100, LED channels at max | **C** · inconsistent with `AssimLight` in 828 Reference rows |

### 4.4 Set-points

- `*_sp` = requested set-points — **sparse** (event-logged; e.g. AICU 58–98 % NaN) → `—`.
- `*_vip` = realised set-points — complete → **C**: `co2_vip`, `dx_vip`, `t_heat_vip`, `t_ventlee_vip`, `t_ventwind_vip`, `t_rail_min_vip`, `t_grow_min_vip`, `assim_vip`, `scr_enrg_vip`, `scr_blck_vip`, `window_pos_lee_vip`, `water_sup_intervals_vip_min`.
- `int_{blue,red,farred,white}_vip` (LED intensity, 0–1000): NaN when HPS lamps are off (LEDs only usable with HPS on) → fill with 0 when `AssimLight = 0`.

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
| `Rain` | Rain status | 1 = rain, 0 = dry |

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
