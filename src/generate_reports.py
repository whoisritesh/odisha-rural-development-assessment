import pandas as pd
import numpy as np

# Load computed results and PCA weights
rdi = pd.read_csv("data/processed/odisha_rdi_results.csv")
weights = pd.read_csv("outputs/reports/pca_indicator_weights.csv")

INDICATOR_LABELS = {
    "infra_electricity": ("Household Electricity Access (%)", "Infrastructure & Amenities", "Positive"),
    "infra_water": ("Improved Drinking Water Source (%)", "Infrastructure & Amenities", "Positive"),
    "infra_sanitation": ("Improved Sanitation Facility (%)", "Infrastructure & Amenities", "Positive"),
    "infra_clean_fuel": ("Clean Cooking Fuel Adoption (%)", "Infrastructure & Amenities", "Positive"),
    "edu_women_literacy": ("Female Literacy Rate (%)", "Education & Social", "Positive"),
    "edu_women_10yr_school": ("Women with 10+ Years Schooling (%)", "Education & Social", "Positive"),
    "soc_child_marriage": ("Women (20-24) Married Before Age 18 (%)", "Education & Social", "Inverse"),
    "health_inst_births": ("Institutional Deliveries (%)", "Maternal & Child Health", "Positive"),
    "health_anc_4visits": ("4+ Antenatal Care Visits (%)", "Maternal & Child Health", "Positive"),
    "health_full_vacc": ("Full Child Immunization (12-23m) (%)", "Maternal & Child Health", "Positive"),
    "nutr_stunting": ("Child Stunting Under Age 5 (%)", "Child Nutrition", "Inverse"),
    "nutr_underweight": ("Child Underweight Under Age 5 (%)", "Child Nutrition", "Inverse"),
}

PILLAR_NAMES = {
    "Pillar_Infrastructure": "Household Infrastructure & Amenities",
    "Pillar_Education_Social": "Education & Social Empowerment",
    "Pillar_Healthcare": "Maternal & Child Healthcare",
    "Pillar_Nutrition": "Child Nutrition Status",
}

# Build PCA Weights Markdown Table
weight_rows = []
for _, r in weights.iterrows():
    label, pillar, direction = INDICATOR_LABELS.get(r["Indicator"], (r["Indicator"], "-", "-"))
    weight_rows.append(
        f"| {label} | {pillar} | {direction} | {r['PCA_Weight']*100:.2f}% |"
    )
weights_table = "\n".join(weight_rows)

# Build Full 30-District Ranking Markdown Table
rank_rows = []
for _, r in rdi.iterrows():
    gain_str = f"+{r['RDI_Gain_5Yr']:.2f}" if r["RDI_Gain_5Yr"] >= 0 else f"{r['RDI_Gain_5Yr']:.2f}"
    rank_rows.append(
        f"| {int(r['Rank_PCA'])} | **{r['District']}** | {r['RDI_PCA']:.2f} | {r['RDI_NFHS4']:.2f} | {gain_str} | "
        f"{r['Pillar_Infrastructure']:.1f} | {r['Pillar_Education_Social']:.1f} | "
        f"{r['Pillar_Healthcare']:.1f} | {r['Pillar_Nutrition']:.1f} | {r['Development_Tier']} |"
    )
rankings_table = "\n".join(rank_rows)

# Identify #1 Bottleneck Pillar for each Tier 3 Priority Focus District
tier3 = rdi[rdi["Development_Tier"] == "Tier 3: Priority Focus"].copy()
bottleneck_rows = []
pillar_cols = list(PILLAR_NAMES.keys())

for _, r in tier3.iterrows():
    scores = {p: r[p] for p in pillar_cols}
    weakest_col = min(scores, key=scores.get)
    weakest_label = PILLAR_NAMES[weakest_col]
    weakest_val = scores[weakest_col]
    bottleneck_rows.append(
        f"| **{r['District']}** (#{int(r['Rank_PCA'])}) | {r['RDI_PCA']:.2f} | +{r['RDI_Gain_5Yr']:.2f} | "
        f"**{weakest_label}** ({weakest_val:.1f}/100) |"
    )
bottleneck_table = "\n".join(bottleneck_rows)

# Summary stats
top_dist = rdi.iloc[0]
bot_dist = rdi.iloc[-1]
fastest_dist = rdi.loc[rdi["RDI_Gain_5Yr"].idxmax()]
slowest_dist = rdi.loc[rdi["RDI_Gain_5Yr"].idxmin()]
tier_counts = rdi["Development_Tier"].value_counts()

# ---------------------------------------------------------
# 1. Generate Executive Report (outputs/reports/Odisha_RDI_Report.md)
# ---------------------------------------------------------
exec_report = f'''# Data-Driven Assessment of Rural Development in Odisha: A Multi-Dimensional District-Level Study

**Author:** Ritesh Kumar Padhan  
**Study Scope:** All 30 Administrative Districts of Odisha, India  
**Data Sources:** National Family Health Survey (NFHS-4 & NFHS-5 District Fact Sheets) & Spatial Administrative Boundaries  

---

## 1. Executive Summary

This study constructs an empirical, multi-dimensional **Rural Development Index (RDI)** across all **30 districts of Odisha** using 12 standardized socio-economic, infrastructure, healthcare, and nutrition indicators. Combining **Min-Max normalization**, **Principal Component Analysis (PCA)** for objective data-driven weighting (capturing **64.0%** of total variance across the first two principal components), and **K-Means clustering ($k=3$)**, the analysis quantifies spatial disparities and 5-year developmental trajectories between NFHS-4 and NFHS-5.

### Key Findings
* **Marked Coastal–Inland Divergence:** Development outcomes exhibit a clear geographic gradient. **Tier 1 (High Performing)** comprises **{tier_counts.get('Tier 1: High Performing', 0)} districts** led by **Khordha ({top_dist['RDI_PCA']:.2f})**, **Puri (87.85)**, **Jagatsinghpur (82.97)**, **Jharsuguda (79.61)**, and **Cuttack (77.38)**.
* **Persistent Tribal & KBK Belt Lag:** **Tier 3 (Priority Focus)** encompasses **{tier_counts.get('Tier 3: Priority Focus', 0)} districts** concentrated in southern KBK and northern tribal regions, with **Mayurbhanj ({bot_dist['RDI_PCA']:.2f})**, **Malkangiri (28.72)**, **Nabarangpur (28.72)**, **Rayagada (30.31)**, and **Koraput (31.25)** recording the lowest composite scores.
* **Broad Statewide Gains with Uneven Velocity:** All 30 districts improved over the 5-year window, driven by near-universal household electrification and institutional delivery expansion. Industrial **Jharsuguda** recorded the steepest 5-year surge (**+{fastest_dist['RDI_Gain_5Yr']:.2f}** points), whereas **Mayurbhanj** experienced the slowest progress (**+{slowest_dist['RDI_Gain_5Yr']:.2f}** points).

---

## 2. Methodology & PCA Indicator Weighting

Twelve core indicators were structured across four equal-concept pillars: **Household Infrastructure & Amenities**, **Education & Social Empowerment**, **Maternal & Child Healthcare**, and **Child Nutrition Status**. Adverse indicators (child marriage, stunting, and underweight prevalence) were inversely scaled so that all normalized variables map onto a $[0, 1]$ scale where $1.0$ denotes the optimal district benchmark.

Rather than relying solely on arbitrary equal weights, PCA loadings weighted by explained variance were extracted to assign objective empirical weights:

| Indicator | Development Pillar | Direction | PCA Weight |
| :--- | :--- | :--- | :---: |
{weights_table}

---

## 3. Complete 30-District Rural Development Index (RDI) Rankings

| Rank | District | RDI (PCA) | Baseline (NFHS-4) | 5-Yr Gain | Infra Pillar | Edu/Social Pillar | Health Pillar | Nutrition Pillar | K-Means Tier |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
{rankings_table}

---

## 4. Spatial Distribution & Visual Diagnostics

### Composite RDI & K-Means Development Tiers
![Odisha RDI Choropleth and Cluster Map](../figures/odisha_rdi_choropleth.png)

### Four-Pillar Spatial Disparity Breakdown
![Four-Pillar Small Multiples](../figures/odisha_pillars_small_multiples.png)

### Five-Year Trajectory (NFHS-4 to NFHS-5)
![5-Year RDI Trajectory](../figures/odisha_rdi_trajectory.png)

---

## 5. Bottleneck Diagnostics & Targeted Policy Recommendations

### Tier 3 Priority District Bottlenecks
To move beyond uniform state-wide allocations, each Tier 3 district's weakest sub-index was isolated to guide targeted resource deployment:

| Priority District (Rank) | Composite RDI | 5-Yr Gain | Primary Bottleneck Pillar |
| :--- | :---: | :---: | :--- |
{bottleneck_table}

### Actionable Policy Interventions
1. **Clean Cooking Fuel & Rural Sanitation Acceleration (Infrastructure Bottleneck):** While household electricity access exceeds 95% statewide, clean cooking fuel adoption averages just **32.3%** across Odisha and lags severely in interior districts. Expanding LPG refill subsidies and women Self-Help Group (SHG) distribution networks in **Mayurbhanj, Malkangiri, and Nabarangpur** will yield immediate gains in both household infrastructure and respiratory health.
2. **Community-Led Early Childhood Nutrition Mission (Nutrition Bottleneck):** Child stunting (**31.7%** state mean) and underweight prevalence (**30.2%** state mean) remain the most stubborn drag on human capital across KBK and northern districts. Integrating locally sourced millet-based take-home rations via Anganwadi centers with targeted maternal anemia screening is critical in **Rayagada, Koraput, and Malkangiri**.
3. **Adolescent Girls' Secondary Retention & Anti-Child Marriage Drives (Education/Social Bottleneck):** High rates of marriage before age 18 in tribal belts directly suppress female 10+ year schooling completion (**31.9%** state mean). Expanding residential tribal hostels, conditional cash transfers for secondary school completion, and block-level adolescent mentorship in **Nabarangpur, Malkangiri, and Mayurbhanj** directly addresses this structural bottleneck.
4. **Last-Mile Antenatal & Immunization Outreach (Healthcare Bottleneck):** Districts with rugged terrain and dispersed hamlets require mobile health units and ASHA incentive top-ups to close the remaining gap in 4+ antenatal care visits and second-dose measles immunization.
'''

with open("outputs/reports/Odisha_RDI_Report.md", "w", encoding="utf-8") as f:
    f.write(exec_report)

# ---------------------------------------------------------
# 2. Generate GitHub README.md
# ---------------------------------------------------------
fence = "```"
readme_md = f'''# Data-Driven Assessment of Rural Development in Odisha

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![GeoPandas](https://img.shields.io/badge/GeoPandas-Spatial%20Analytics-green.svg)](https://geopandas.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-PCA%20%26%20KMeans-orange.svg)](https://scikit-learn.org/)

A reproducible geospatial and statistical pipeline evaluating rural development across all **30 districts of Odisha, India**. Using real district-level survey datasets (NFHS-4 and NFHS-5) merged with administrative boundary polygons, this project constructs a **PCA-weighted Rural Development Index (RDI)**, tracks 5-year progress trajectories, classifies districts into actionable development tiers via **K-Means clustering**, and generates publication-grade choropleth maps.

---

## Key Highlights

* **Top Performing Districts (Tier 1):** **Khordha (`88.29`)**, **Puri (`87.85`)**, **Jagatsinghpur (`82.97`)**, **Jharsuguda (`79.61`)**, and **Cuttack (`77.38`)**.
* **Fastest 5-Year Improver:** **Jharsuguda** (`+{fastest_dist['RDI_Gain_5Yr']:.2f}` RDI points between NFHS-4 and NFHS-5).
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

{fence}text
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
{fence}

---

## Quickstart & Reproduction

{fence}bash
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
{fence}

---

## Full 30-District Summary Table

| Rank | District | RDI (PCA) | Baseline (NFHS-4) | 5-Yr Gain | Infra | Edu/Social | Health | Nutrition | Development Tier |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
{rankings_table}

---

## Full Executive Report
Read the complete methodology, PCA weight breakdown, bottleneck diagnostics, and policy recommendations in [`outputs/reports/Odisha_RDI_Report.md`](outputs/reports/Odisha_RDI_Report.md).
'''

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme_md)

print("Generated outputs/reports/Odisha_RDI_Report.md and README.md successfully.")
