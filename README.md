# ⚡ Watts-Next — Analysis and Prediction of Energy Consumption in France

**A community-driven use case project** exploring annual electricity and gas consumption
across French municipalities/departments/regions — combining open data, data enrichment with linked data, time series 
forecasting, explainability, and uncertainty quantification.

The idea of this project was born on the **P16 day** - a day when developers of P16 ecosystem got together and asked *"What can we build together?"* to showcase the features and integration of P16 packages and to tackle a real-world problem. The original code is preserved.

On that day a general theme of analyzing the **energy consumption in France** was identified as a hot topic that can benefit from of the tools in the current P16 ecosystem. 

Detailed energy consumption in France is published for every commune ([Open Data GRD](https://portail.agenceore.fr/pages/accueil)). [Wikidata](https://www.wikidata.org/wiki/Wikidata:Main_Page) is an open knowledge base that can extend the dataset with complementary data. 

The data is there. The tools are there. **Now we are asking YOU to contribute to this effort.** 🙌 Whether you want to:

- 🔍 explore and clean data with `skrub`
- 🔗 link datasets to Wikidata knowledge
- 📈 forecast consumption with `aeon`
- 🧠 explain model parameters with `shapash`
- 🎯 learn and predict consumption patterns with `tslearn`
- 📊 quantify uncertainty with `MAPIE`
- 🖼️ visualize data or results

...there is a notebook waiting for your contribution.

The pipeline and example tasks below are not prescriptive — they are sparks to ignite your imagination. **Let your creative juices flow** ✨. 

Please update this README as you progress. 

---

## 📦 Dataset

**Source:** [Open Data GRD](https://portail.agenceore.fr/pages/explore?explorepath=datasets%2Fconsommation-annuelle-d-electricite-et-gaz-par-commune)

| Property | Value |
|---|---|
| Publisher | Agence ORE |
| Coverage | France (all communes) |
| Period | 2011 – 2024 |
| Rows | ~3.4 million |
| License | [Licence Ouverte / Open Licence v2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence) |
| Format | CSV (~840 MB) → converted to Parquet (~150 MB) |
| Key columns | `filiere` (Electricité / Gaz), `annee`, `code_commune`, `code_departement`, `code_region`, `conso_totale_mwh`, `taux_de_chauffage_electrique`,`taux_de_logements_collectifs`, and many more socio-demographic indicators.|

---

## 🗺️ Project Pipeline

```
Open Data (CSV)
      │
      ▼
1️⃣  Data Download & Conversion (Parquet via `polars`)
      │
      ▼
2️⃣  Semantic Enrichment (Wikidata via `sparql-dataframe`)
      │
      ▼
3️⃣  Data Cleaning & Feature Engineering (`skrub`)
      │                                      |
      ▼                                      ▼
4️⃣  ARIMA Forecasting (`aeon`)          6️⃣ Classification/Regression on Time Series (`tslearn`) 
      │                                      |                    
      ▼                                      ▼
5️⃣ Model Explainability (`Shapash`)     7️⃣ Prediction Intervals (`MAPIE`)

```
Each step is a **self-contained notebook** — you can contribute to just one step without
needing to understand the entire pipeline. 👇

---

## 🔬 Use Case Steps

### 1️⃣ Data Download & Conversion
The raw CSV (~840 MB) can be downloaded from [Open Data GRD](https://portail.agenceore.fr/pages/accueil) and converted to Parquet for fast querying.

```bash
python download_data.py
```

Data files are stored in the data/ folder. Please Do NOT commit very large data files.

---

### 2️⃣ Data Enrichment from Wikidata 
Each French commune/department/region has a code (`code_commune` = INSEE code) that can be used to enrich the dataset with additional attributes from *Wikidata* using SPARQL queries:

The query and code is already developed to extract *population* and *area* per commune per year:

```bash
python wikidata_extraction_other.py
```

Querying *Wikidata* takes time and since it was already done the compressed data is saved in the ./data directory.

---

### 3️⃣ Data Cleaning & Feature Engineering with `skrub`
Use **[skrub](https://skrub-data.org/)** to explore and wrangle the data:

#### 💡 Example Task: *"Clean and Forge"*
> Clean column names and handle missing values 
> Join the energy dataset with the Wikidata-enriched commune table 
> Aggregate the data per department, region, etc...
> Construct time series

---

### 4️⃣ ARIMA Forecasting with `aeon`
**[aeon](https://www.aeon-toolkit.org/)** provides a scikit-learn compatible interface for
time series forecasting. 

#### 💡 Example Task: *"The Cold Winter of 2024"*
> The French government wants to anticipate electricity grid stress for winter 2026.
> **Fit one AutoARIMA model per département** on electricity consumption
> (2011–2023), then validate forecast for 2024 against the actual 2024 values.
> Does consumption show a **consistent downward trend** post-2018?
>   (French energy sobriety policies)
>
> 🚀 **Bonus** Re-train on the full dataset (2011–2024) and forecast
> 2025–2026. No ground truth to validate against — but that's the real world!
>
> Does `aeon` support ARIMAX? In this case it would be interesting to see if exogenous variable **population density** (calculated from Wikipedia data) has an impact.

✅ Feasibility confirmed: 14 years of data (2011–2024) should provide a valid time series length for ARIMA model.

---

### 5️⃣ ARIMA Explainability with `shapash`
**[shapash](https://shapash.readthedocs.io/)** is used to explain which input features are most influential.

#### 💡 Example Task: *"Why Did Paris Forecast Better Than Lyon?"*
> In step 4️⃣ we obtained **one ARIMA model per department**, each with its own
> fitted parameters `(p, d, q)` and a forecast error (RMSE for 2024).
> Now the question is: **what makes some departments easier to forecast than others?**


---

### 6️⃣ Time Series ML with `tslearn`
**[tslearn](https://tslearn.readthedocs.io/)** provides machine learning tools for the analysis of time series.

#### 💡 Example Task: *"Predict 2024 Consumption from Historical Profile"*
> Can the **shape of a department's consumption curve** (2011–2023) predict
> its 2024 consumption level?

✅ Feasibility confirmed: `tslearn` DTW works with 14 timesteps.

---

### 7️⃣ Prediction Intervals with `MAPIE`
**[MAPIE](https://mapie.readthedocs.io/)** wraps a model from step 6 to produce *conformal prediction intervals*, quantifying uncertainty in consumption forecasts.

#### 💡 Example Task: *"How Confident Are We?"*
> A point prediction alone is not enough for energy policy decisions. It would be useful to know:
> 
> - Which départements have the highest  uncertainty in their 2024 forecast, **widest prediction intervals**?
> - Does actual 2024 consumption fall **within the predicted interval**
>   for at least 90% of departments? 
>
> 🚀 **Bonus:** Plot a map of France coloured by **interval width** —
> a literal *"uncertainty map of French energy consumption"* 🗺️

---

## 🛠️ Setup

### Prerequisites
- Python 3.11+
- ~2 GB free disk space (for data)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/watts-next.git
cd watts-next

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

```

---

## 📁 Project Structure

```
watts-next/
├── data/ # (git-ignored)
│   ├── consommation-annuelle-d-electricite-et-gaz-par-commune.parquet  
│   ├── consommation-annuelle-d-electricite-et-gaz-par-commune-metadata.json
│   └── wikidata_data_all.csv
├── notebooks/
│   ├── 01_eda.ipynb                  # Exploratory Data Analysis 
│   ├── 02_wikidata_enrichment.ipynb  # Enrichment from Knowledge Graph 
│   ├── 03_arima_forecasting.ipynb    # ARIMA with aeon
│   ├── 04_explainability.ipynb       # shapash explanations
│   ├── 05_ts_regression.ipynb        # tslearn regression
│   └── 06_prediction_intervals.ipynb # MAPIE uncertainty quantification
├── download_data.py
├── energy_dataviz.py
├── p16day.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📚 Dependencies

| Package | Version | Purpose |
|---|---|---|
| `polars` | ≥1.0 | Fast DataFrame operations |
| `pandas` | ≥2.0 | DataFrame (Pandas-based tools) |
| `skrub` | ≥0.3 | Data cleaning, EDA, encoding |
| `aeon` | ≥0.9 | ARIMA & time series forecasting |
| `shapash` | ≥2.3 | Model explainability |
| `tslearn` | ≥0.6 | Time series ML |
| `mapie` | ≥0.8 | Prediction intervals |
| `sparql_dataframe` | ≥0.4 | Wikidata queries |
| `geopandas` | ≥0.14 | Geospatial visualisation |
| `matplotlib` | ≥3.8 | Plotting |

---


