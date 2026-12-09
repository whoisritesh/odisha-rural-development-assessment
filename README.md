# Data-Driven Assessment of Rural Development in Odisha

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![GeoPandas](https://img.shields.io/badge/GeoPandas-Spatial%20Analytics-green.svg)](https://geopandas.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-PCA%20%26%20KMeans-orange.svg)](https://scikit-learn.org/)

A reproducible geospatial and statistical pipeline evaluating rural development across all **30 districts of Odisha, India**. Using real district-level survey datasets (NFHS-4 and NFHS-5) merged with administrative boundary polygons, this project constructs a **PCA-weighted Rural Development Index (RDI)**, tracks 5-year progress trajectories, classifies districts into actionable development tiers via **K-Means clustering**, and generates publication-grade choropleth maps.

---

## Key Highlights

* **Top Performing Districts (Tier 1):** **Khordha (`88.29`)**, **Puri (`87.85`)**, **Jagatsinghpur (`82.97`)**, **Jharsuguda (`79.61`)**, and **Cuttack (`77.38`)**.
* **Fastest 5-Year Improver:** **Jharsuguda** (`+45.41` RDI points between NFHS-4 and NFHS-5).
* **Priority Focus Districts (Tier 3):** **Mayurbhanj (`25.03`)**, **Malkangiri (`28.72`)**, **Nabarangpur (`28.72`)**, **Rayagada (`30.31`)**, and **Koraput (`31.25`)**.
* **Dimensionality Reduction:** Principal Component Analysis captures **64.0%** of cross-district variance across the first two components to derive objective indicator weights.

---

## Visual Gallery

### 1. Composite Rural Development Index & K-Means District Tiers
![Odisha RDI Choropleth](outputs/figures/odisha_rdi_choropleth.png)

### 2. Four-Pillar Spatial Disparity Maps
![Four-Pillar Spatial Comparison](outputs/figures/odisha_pillars_small_multiples.png)

### 3. Five-Year District Trajectory (NFHS-4 vs. NFHS-5)
![5-Year RDI Trajectory](outputs/figures/odisha_rdi_trajectory.png)

---

## Repository Architecture

```text
/mnt/d/project/
├── data/
│   ├── raw/                  # Unmodified NFHS-5 & India district boundary GeoJSON
│   └── processed/            # Standardized 30-district GeoJSON & merged RDI matrix
├── src/
│   ├── clean_districts.py    # Master 30-district alias mapper & Min-Max scaler
│   ├── fetch_geojson.py      # Spatial boundary downloader & polygon dissolver
│   ├── fetch_odisha_nfhs5.py # Automated NFHS-5 Phase 1+2 dataset fetcher
│   ├── extract_odisha_indicators.py # Odisha filter & numeric cleaner
│   ├── build_rdi.py          # PCA weighting, sub-index computation & K-Means clustering
│   ├── plot_maps.py          # 300-DPI GeoPandas choropleth & trajectory generator
│   └── generate_reports.py   # Automated Markdown executive report & README builder
├── outputs/
│   ├── figures/              # High-resolution PNG maps and charts
│   └── reports/              # PCA weights CSV, indicator catalog & executive report
├── requirements.txt          # Pinned Python dependencies
└── README.md                 # Project documentation
```

---

## Quickstart & Reproduction

```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Extract and standardize Odisha's 30 districts
python3 src/extract_odisha_indicators.py

# 3. Compute PCA Rural Development Index & K-Means tiers
python3 src/build_rdi.py

# 4. Generate 300-DPI GeoPandas choropleths and trajectory charts
python3 src/plot_maps.py

# 5. Regenerate executive report and README
python3 src/generate_reports.py
```

---

## Full 30-District Summary Table

| Rank | District | RDI (PCA) | Baseline (NFHS-4) | 5-Yr Gain | Infra | Edu/Social | Health | Nutrition | Development Tier |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | **Khordha** | 88.29 | 48.43 | +39.86 | 96.1 | 85.4 | 74.9 | 85.4 | Tier 1: High Performing |
| 2 | **Puri** | 87.85 | 54.85 | +33.01 | 79.2 | 88.4 | 90.7 | 98.6 | Tier 1: High Performing |
| 3 | **Jagatsinghpur** | 82.97 | 51.81 | +31.15 | 69.0 | 94.1 | 74.4 | 100.0 | Tier 1: High Performing |
| 4 | **Jharsuguda** | 79.61 | 38.81 | +40.80 | 74.4 | 87.9 | 94.0 | 55.3 | Tier 1: High Performing |
| 5 | **Cuttack** | 77.38 | 42.12 | +35.26 | 71.8 | 82.7 | 74.8 | 77.3 | Tier 1: High Performing |
| 6 | **Ganjam** | 73.93 | 28.52 | +45.41 | 92.1 | 58.4 | 64.2 | 71.7 | Tier 1: High Performing |
| 7 | **Kendrapara** | 72.36 | 36.47 | +35.88 | 69.2 | 92.3 | 54.5 | 65.6 | Tier 1: High Performing |
| 8 | **Subarnapur** | 71.58 | 28.40 | +43.18 | 77.4 | 73.9 | 87.0 | 40.6 | Tier 2: Transitioning |
| 9 | **Nayagarh** | 70.05 | 30.61 | +39.44 | 69.3 | 46.4 | 88.2 | 76.1 | Tier 1: High Performing |
| 10 | **Sambalpur** | 68.89 | 27.35 | +41.54 | 74.2 | 79.0 | 91.6 | 20.3 | Tier 2: Transitioning |
| 11 | **Balangir** | 65.18 | 24.73 | +40.45 | 69.1 | 64.8 | 91.3 | 31.3 | Tier 2: Transitioning |
| 12 | **Bargarh** | 64.94 | 24.89 | +40.05 | 70.6 | 79.0 | 73.5 | 32.0 | Tier 2: Transitioning |
| 13 | **Balasore** | 63.95 | 25.53 | +38.41 | 72.2 | 63.0 | 57.8 | 65.7 | Tier 1: High Performing |
| 14 | **Bhadrak** | 63.34 | 31.41 | +31.93 | 65.7 | 82.7 | 53.6 | 44.2 | Tier 2: Transitioning |
| 15 | **Jajpur** | 60.33 | 38.70 | +21.62 | 50.1 | 79.7 | 43.4 | 65.1 | Tier 1: High Performing |
| 16 | **Sundargarh** | 58.74 | 31.53 | +27.21 | 69.6 | 72.2 | 44.2 | 35.0 | Tier 2: Transitioning |
| 17 | **Deogarh** | 56.58 | 20.79 | +35.79 | 52.9 | 58.4 | 76.8 | 42.8 | Tier 2: Transitioning |
| 18 | **Kalahandi** | 56.01 | 16.49 | +39.53 | 66.6 | 53.1 | 68.7 | 36.4 | Tier 2: Transitioning |
| 19 | **Angul** | 55.48 | 28.83 | +26.65 | 50.1 | 58.7 | 54.6 | 48.7 | Tier 2: Transitioning |
| 20 | **Dhenkanal** | 53.26 | 31.77 | +21.49 | 36.9 | 60.9 | 60.9 | 41.0 | Tier 2: Transitioning |
| 21 | **Kandhamal** | 50.77 | 11.83 | +38.94 | 31.6 | 55.5 | 77.4 | 32.2 | Tier 2: Transitioning |
| 22 | **Boudh** | 49.76 | 20.41 | +29.35 | 53.9 | 52.0 | 67.1 | 23.0 | Tier 2: Transitioning |
| 23 | **Nuapada** | 43.66 | 23.20 | +20.46 | 52.8 | 48.8 | 65.9 | 14.0 | Tier 2: Transitioning |
| 24 | **Gajapati** | 34.70 | 12.84 | +21.86 | 41.1 | 26.8 | 53.1 | 18.7 | Tier 3: Priority Focus |
| 25 | **Keonjhar** | 31.59 | 11.11 | +20.48 | 34.6 | 44.8 | 26.3 | 26.4 | Tier 3: Priority Focus |
| 26 | **Koraput** | 31.25 | 6.51 | +24.74 | 41.9 | 9.2 | 65.0 | 20.3 | Tier 3: Priority Focus |
| 27 | **Rayagada** | 30.31 | 7.02 | +23.29 | 51.8 | 14.1 | 46.9 | 10.7 | Tier 3: Priority Focus |
| 28 | **Nabarangpur** | 28.72 | 6.65 | +22.07 | 48.7 | 1.5 | 72.5 | 0.3 | Tier 3: Priority Focus |
| 29 | **Malkangiri** | 28.72 | 5.29 | +23.42 | 40.3 | 7.6 | 72.0 | 7.0 | Tier 3: Priority Focus |
| 30 | **Mayurbhanj** | 25.03 | 14.58 | +10.46 | 22.5 | 33.8 | 32.7 | 13.2 | Tier 3: Priority Focus |

---

## Full Executive Report
Read the complete methodology, PCA weight breakdown, bottleneck diagnostics, and policy recommendations in [`outputs/reports/Odisha_RDI_Report.md`](outputs/reports/Odisha_RDI_Report.md).
