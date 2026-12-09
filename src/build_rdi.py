import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import sys
sys.path.append("src")
from clean_districts import minmax_normalize

# Load extracted long-format Odisha NFHS-5/4 data
od = pd.read_csv("data/processed/odisha_nfhs5_long.csv")

# 12 Core Indicators across 4 Rural Development Pillars (3 per pillar)
SELECTED_INDICATORS = {
    # Pillar 1: Basic Household Infrastructure & Amenities
    "Population living in households with electricity (%)": ("infra_electricity", False),
    "Population living in households with an improved drinkingwater source (%)": ("infra_water", False),
    "Population living in households that use an improved sanitation facility (%)": ("infra_sanitation", False),
    "Households using clean fuel for cooking (%)": ("infra_clean_fuel", False),

    # Pillar 2: Education & Social Empowerment
    "Women who are literate (%)": ("edu_women_literacy", False),
    "Women with 10 or more years of schooling (%)": ("edu_women_10yr_school", False),
    "Women age 2024 years married before age 18 years (%)": ("soc_child_marriage", True),  # Inverse: lower is better

    # Pillar 3: Healthcare Access & Maternal/Child Care
    "Institutional births (%)": ("health_inst_births", False),
    "Mothers who had at least 4 antenatal care visits (%)": ("health_anc_4visits", False),
    "Children age 12-23 months fully vaccinated based on information from either vaccination card or mother's recall (%)": ("health_full_vacc", False),

    # Pillar 4: Nutrition & Human Capital
    "Children under 5 years who are stunted (height for age) (%)": ("nutr_stunting", True),  # Inverse: lower is better
    "Children under 5 years who are underweight (weight for age) (%)": ("nutr_underweight", True),  # Inverse: lower is better
}

sub = od[od["Indicator"].isin(SELECTED_INDICATORS.keys())].copy()
sub["short_name"] = sub["Indicator"].map(lambda x: SELECTED_INDICATORS[x][0])

# Pivot NFHS-5 and NFHS-4 matrices (30 districts x 12 indicators)
df5 = sub.pivot(index="District", columns="short_name", values="NFHS 5").reset_index()
df4 = sub.pivot(index="District", columns="short_name", values="NFHS 4").reset_index()

cols = [v[0] for v in SELECTED_INDICATORS.values()]
inverse_cols = [v[0] for v in SELECTED_INDICATORS.values() if v[1]]

# Impute any rare missing value with column median (safeguard)
for c in cols:
    df5[c] = df5[c].fillna(df5[c].median())
    df4[c] = df4[c].fillna(df4[c].median())

# Normalize 0-1 (higher = better development outcome)
df5_norm = minmax_normalize(df5, cols, inverse_cols=inverse_cols)
norm_cols = [f"{c}_norm" for c in cols]

# Compute 4 Pillar Sub-Indices (0 to 100 scale)
df5_norm["Pillar_Infrastructure"] = df5_norm[["infra_electricity_norm", "infra_water_norm", "infra_sanitation_norm", "infra_clean_fuel_norm"]].mean(axis=1) * 100
df5_norm["Pillar_Education_Social"] = df5_norm[["edu_women_literacy_norm", "edu_women_10yr_school_norm", "soc_child_marriage_norm"]].mean(axis=1) * 100
df5_norm["Pillar_Healthcare"] = df5_norm[["health_inst_births_norm", "health_anc_4visits_norm", "health_full_vacc_norm"]].mean(axis=1) * 100
df5_norm["Pillar_Nutrition"] = df5_norm[["nutr_stunting_norm", "nutr_underweight_norm"]].mean(axis=1) * 100

# Equal-weighted RDI (0-100)
pillars = ["Pillar_Infrastructure", "Pillar_Education_Social", "Pillar_Healthcare", "Pillar_Nutrition"]
df5_norm["RDI_Equal"] = df5_norm[pillars].mean(axis=1)

# Objective PCA-Weighted RDI (using variance-explained weights across PC1 & PC2)
X_scaled = StandardScaler().fit_transform(df5_norm[norm_cols])
pca = PCA(n_components=2, random_state=42)
pca.fit(X_scaled)

# Compute indicator weights from absolute loadings weighted by explained variance
loadings = np.abs(pca.components_.T) * pca.explained_variance_ratio_
weights = loadings.sum(axis=1)
weights = weights / weights.sum()

df5_norm["RDI_PCA"] = (df5_norm[norm_cols].values @ weights) * 100
df5_norm["Rank_PCA"] = df5_norm["RDI_PCA"].rank(ascending=False).astype(int)

# Compute NFHS-4 -> NFHS-5 improvement on RDI_Equal using NFHS-5 min-max bounds
df4_aligned = df4.copy()
for c in cols:
    min_v, max_v = df5[c].min(), df5[c].max()
    if c in inverse_cols:
        df4_aligned[f"{c}_norm"] = np.clip((max_v - df4_aligned[c]) / (max_v - min_v), 0, 1)
    else:
        df4_aligned[f"{c}_norm"] = np.clip((df4_aligned[c] - min_v) / (max_v - min_v), 0, 1)

df4_aligned["RDI_NFHS4"] = (df4_aligned[norm_cols].values @ weights) * 100
df5_norm = df5_norm.merge(df4_aligned[["District", "RDI_NFHS4"]], on="District")
df5_norm["RDI_Gain_5Yr"] = df5_norm["RDI_PCA"] - df5_norm["RDI_NFHS4"]

# K-Means Clustering (k=3 Development Tiers)
kmeans = KMeans(n_clusters=3, random_state=42, n_init=20)
raw_clusters = kmeans.fit_predict(df5_norm[pillars])

# Order clusters from Highest RDI (Tier 1) to Lowest RDI (Tier 3)
cluster_means = pd.Series(df5_norm["RDI_PCA"].values).groupby(raw_clusters).mean().sort_values(ascending=False)
tier_map = {
    cluster_means.index[0]: "Tier 1: High Performing",
    cluster_means.index[1]: "Tier 2: Transitioning",
    cluster_means.index[2]: "Tier 3: Priority Focus"
}
df5_norm["Development_Tier"] = pd.Series(raw_clusters).map(tier_map)

# Save master analytical table and PCA weights
df5_norm = df5_norm.sort_values("Rank_PCA").reset_index(drop=True)
df5_norm.to_csv("data/processed/odisha_rdi_results.csv", index=False)

weight_df = pd.DataFrame({"Indicator": cols, "PCA_Weight": np.round(weights, 4)}).sort_values("PCA_Weight", ascending=False)
weight_df.to_csv("outputs/reports/pca_indicator_weights.csv", index=False)

print(f"PCA Variance Explained (PC1 + PC2): {pca.explained_variance_ratio_.sum()*100:.1f}%")
print("\n=== TOP 5 DISTRICTS (RDI_PCA) ===")
print(df5_norm[["Rank_PCA", "District", "RDI_PCA", "RDI_Gain_5Yr", "Development_Tier"]].head(5).to_string(index=False))
print("\n=== BOTTOM 5 DISTRICTS (RDI_PCA) ===")
print(df5_norm[["Rank_PCA", "District", "RDI_PCA", "RDI_Gain_5Yr", "Development_Tier"]].tail(5).to_string(index=False))
print("\n=== CLUSTER TIER COUNTS ===")
print(df5_norm["Development_Tier"].value_counts().to_string())
