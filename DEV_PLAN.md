# ⚡ Watts-Next — Development Plan

> Last updated: April 2, 2026

---

## 🗺️ Pipeline Overview

```
Open Data (CSV / Parquet)
        │
        ▼
01_eda.ipynb  ──────────────────────────────────────────────────────────────────
│  skrub.Cleaner      → sanitise dtypes, drop high-null columns               │
│  polars             → filter Electricité, extract year, deduplicate          │
│  Wikidata CSV       → join population + area per commune × year              │
│  Aggregations       → df_commune / df_departement / df_region (→ Parquet)   │
└──────────────────────────────────────────────────────────────────────────────
        │
        ├──► 03_arima_forecasting.ipynb  (df_departement)
        │         aeon AutoARIMA, one model per département
        │         Validate 2011-2023 → forecast 2024, compute RMSE
        │
        ├──► 04_explainability.ipynb  (df_departement + ARIMA outputs)
        │         shapash: explain ARIMA (p,d,q) params + RMSE
        │         "Why did Paris forecast better than Lyon?"
        │
        ├──► 05_ts_regression.ipynb  (df_departement)
        │         tslearn: cluster départements by consumption profile
        │         KNeighborsTimeSeriesRegressor: predict 2024 from 2011–2023
        │
        └──► 06_prediction_intervals.ipynb  (df_departement + tslearn model)
                  MAPIE: conformal prediction intervals on tslearn regression
                  "How confident are we?" — uncertainty map of France
```

---

## 📦 Data Assets

All produced by `01_eda.ipynb` and saved to `data/`:

| File | Granularity | Rows (approx) | Used by |
|------|-------------|---------------|---------|
| `df_commune.parquet` | commune × year | ~500 K | `05`, `06` |
| `df_departement.parquet` | département × year | ~1,400 | `03`, `04`, `05`, `06` |
| `df_region.parquet` | region × year | ~250 | `03`, `04` (validation) |

### Target Variables (all granularities)

| Column | Description | Best for |
|--------|-------------|---------|
| `conso_totale_mwh` | Total consumption (MWh) | ARIMA, tslearn regression |
| `conso_moyenne_mwh` | Avg consumption per site | Normalised baseline |
| `part_thermosensible` | % thermosensitive consumption | Climate-driven modelling |
| `conso_per_capita` | Consumption per inhabitant (MWh) | Cross-commune comparison, MAPIE |

### Engineered Features

| Column | Formula | Purpose |
|--------|---------|---------|
| `population_density` | `pop / area_km2` | Urbanisation proxy |
| `conso_totale_mwh_yoy` | YoY % change | Trend / sobriety signal |

---

## 🔬 Notebook Specifications

### `01_eda.ipynb` ✅ In Progress
**Owner:** open  
**Packages:** `polars`, `skrub`

- [x] Load Parquet consumption data
- [x] `skrub.Cleaner` — sanitise dtypes, handle nulls
- [x] Filter to Electricité, extract `year`
- [x] Load & clean Wikidata (population + area per commune × year)
- [x] Deduplicate Wikidata (keep highest pop per insee × year)
- [x] Impute missing population (forward + backward fill per commune)
- [x] Left join consumption ← Wikidata on `(code_commune, year)`
- [x] Aggregate to commune / département / region level
- [x] Compute 4 targets + 2 engineered features at all levels
- [x] Save `df_commune`, `df_departement`, `df_region` to Parquet
- [ ] Add visualisations (time series plots per region, distribution of targets)

---

### `03_arima_forecasting.ipynb` 🔲 TODO
**Owner:** open  
**Packages:** `aeon`, `polars`  
**Input:** `data/df_departement.parquet`

**Task: "The Cold Winter of 2024"**
- [ ] Load `df_departement`, pivot to wide format (one column per département)
- [ ] Fit one `AutoARIMA` per département on `conso_totale_mwh` (2011–2023)
- [ ] Forecast 2024, compute RMSE vs actual 2024 values
- [ ] Store results: `arima_results.parquet` (département, p, d, q, RMSE, forecast_2024)
- [ ] 🚀 Bonus: re-train on 2011–2024, forecast 2025–2026
- [ ] 🚀 Bonus: try ARIMAX with `population_density` as exogenous variable

**Key question:** Does consumption show a consistent downward trend post-2018 (French energy sobriety policies)?

---

### `04_explainability.ipynb` 🔲 TODO
**Owner:** open  
**Packages:** `shapash`, `sklearn`  
**Input:** `data/df_departement.parquet` + `arima_results.parquet`

**Task: "Why Did Paris Forecast Better Than Lyon?"**
- [ ] Features: ARIMA `(p, d, q)`, `population_density`, `conso_per_capita`, `part_thermosensible`, `nom_region`
- [ ] Target: RMSE per département
- [ ] Fit a `RandomForestRegressor` on ARIMA diagnostics
- [ ] Use `shapash.SmartExplainer` to explain feature importances
- [ ] Visualise: which features most influence forecast error?

---

### `05_ts_regression.ipynb` 🔲 TODO
**Owner:** open  
**Packages:** `tslearn`, `skrub`  
**Input:** `data/df_departement.parquet`

**Task: "Predict 2024 Consumption from Historical Profile"**
- [ ] Prepare time series: each département = one time series of `conso_totale_mwh` (2011–2023)
- [ ] `skrub.TableVectorizer` — encode `nom_region`, `type_epci`, static features
- [ ] Cluster with `tslearn.TimeSeriesKMeans` (DTW metric) — group by consumption pattern
- [ ] Regress with `KNeighborsTimeSeriesRegressor` — predict 2024 consumption
- [ ] Evaluate: MAE, RMSE, R² on 2024 holdout
- [ ] Save model + predictions → `ts_regression_results.parquet`

**Key question:** Can the shape of a département's consumption curve predict its 2024 level?

---

### `06_prediction_intervals.ipynb` 🔲 TODO
**Owner:** open  
**Packages:** `MAPIE`, `tslearn`, `matplotlib`  
**Input:** `data/df_departement.parquet` + tslearn model from `05`

**Task: "How Confident Are We?"**
- [ ] Wrap the tslearn regressor in `MapieRegressor` (method="plus", cv=5)
- [ ] Generate 90% conformal prediction intervals for 2024
- [ ] Evaluate: does actual 2024 consumption fall within the interval for ≥90% of départements?
- [ ] Identify départements with widest vs narrowest intervals
- [ ] 🚀 Bonus: plot a choropleth map of France coloured by **interval width** using `departements.geojson`

**Key question:** Which départements have the highest forecast uncertainty?

---

## 🛠️ Technical Decisions

### Why département-level for tslearn + MAPIE?
- ~100 time series × 14 years — sweet spot for DTW clustering
- Enough samples for conformal prediction to be statistically valid
- Matches ARIMA notebook granularity → easy cross-comparison

### Why `conso_totale_mwh` as primary target?
- Direct business metric (total demand on the grid)
- Non-negative, continuous — well suited for regression
- Available at all granularities without data loss

### Why `conso_per_capita` as secondary target?
- Removes population confounding for cross-département comparison
- More stable time series (less variance) → better for MAPIE intervals
- Meaningful for policy: energy intensity per person

### skrub role in the pipeline
- `Cleaner`: dtype sanitisation, null handling at ingest
- `TableVectorizer`: encode categorical columns (region, EPCI type) for tslearn features
- `TableReport`: exploratory reporting at each stage

---

## 📋 Open Questions / TODO

- [ ] Should we use `dju_a_tn` (degree days at real temperature) as an exogenous variable for ARIMAX?
- [ ] `part_thermosensible` has many nulls at commune level — consider département-level only
- [ ] Explore `taux_de_chauffage_electrique` as a static feature in tslearn
- [ ] Add a `02_wikidata_enrichment.ipynb` section explaining the SPARQL extraction
- [ ] Consider EPCI-level aggregation as an alternative to département for `05`/`06`
- [ ] Investigate the ~2018 inflection point (sobriety policy) in ARIMA trends

---

## 👥 How to Contribute

Each notebook is **self-contained** — it reads from `data/*.parquet` and writes its outputs back.  
You can contribute to just one step. Pick a `🔲 TODO` notebook above and:

1. Fork the repo
2. Open the notebook
3. Replace the placeholder cells with your implementation
4. Run all cells top-to-bottom
5. Update this `DEV_PLAN.md` (check the boxes ✅)
6. Open a PR!
