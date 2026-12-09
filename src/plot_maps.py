import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

gdf = gpd.read_file("data/processed/odisha_districts.geojson")
rdi = pd.read_csv("data/processed/odisha_rdi_results.csv")
merged = gdf.merge(rdi, on="District")

# Compute representative points for clean district labels
merged["label_pt"] = merged.geometry.representative_point()

# 1. Main Composite RDI & Cluster Tier Map
fig, axes = plt.subplots(1, 2, figsize=(18, 8.5), dpi=300)

# Left panel: Continuous RDI_PCA score
merged.plot(
    column="RDI_PCA",
    cmap="YlGnBu",
    linewidth=0.8,
    edgecolor="#222222",
    legend=True,
    legend_kwds={"label": "Rural Development Index (0–100)", "shrink": 0.65},
    ax=axes[0]
)
for _, row in merged.iterrows():
    axes[0].annotate(
        f"{row['District']}\n({row['RDI_PCA']:.1f})",
        xy=(row["label_pt"].x, row["label_pt"].y),
        ha="center", va="center", fontsize=6.2, fontweight="bold", color="#111111"
    )
axes[0].set_title("Odisha Rural Development Index (RDI - PCA Weighted)", fontsize=13, fontweight="bold", pad=12)
axes[0].axis("off")

# Right panel: K-Means Development Tiers
tier_colors = {
    "Tier 1: High Performing": "#1b7837",
    "Tier 2: Transitioning": "#fdae61",
    "Tier 3: Priority Focus": "#d73027"
}
merged["tier_color"] = merged["Development_Tier"].map(tier_colors)
merged.plot(color=merged["tier_color"], linewidth=0.8, edgecolor="#222222", ax=axes[1])

for _, row in merged.iterrows():
    axes[1].annotate(
        row["District"],
        xy=(row["label_pt"].x, row["label_pt"].y),
        ha="center", va="center", fontsize=6.5, fontweight="bold", color="#111111"
    )

patches = [mpatches.Patch(color=c, label=lbl) for lbl, c in tier_colors.items()]
axes[1].legend(handles=patches, loc="lower right", frameon=True, fontsize=9.5, title="K-Means Clusters")
axes[1].set_title("District Development Tiers (K-Means Clustering)", fontsize=13, fontweight="bold", pad=12)
axes[1].axis("off")

plt.tight_layout()
plt.savefig("outputs/figures/odisha_rdi_choropleth.png", bbox_inches="tight")
plt.close()

# 2. Four-Pillar Spatial Comparison
fig, axes = plt.subplots(2, 2, figsize=(16, 13), dpi=300)
pillar_specs = [
    ("Pillar_Infrastructure", "Pillar 1: Household Infrastructure & Amenities", "Blues"),
    ("Pillar_Education_Social", "Pillar 2: Education & Social Empowerment", "Purples"),
    ("Pillar_Healthcare", "Pillar 3: Maternal & Child Healthcare", "Greens"),
    ("Pillar_Nutrition", "Pillar 4: Child Nutrition Status", "Oranges"),
]

for ax, (col, title, cmap) in zip(axes.flat, pillar_specs):
    merged.plot(
        column=col, cmap=cmap, linewidth=0.7, edgecolor="#333333",
        legend=True, legend_kwds={"shrink": 0.65, "label": "Sub-Index (0–100)"}, ax=ax
    )
    for _, row in merged.iterrows():
        ax.annotate(row["District"], xy=(row["label_pt"].x, row["label_pt"].y),
                    ha="center", va="center", fontsize=5.5, color="#111111")
    ax.set_title(title, fontsize=11.5, fontweight="bold")
    ax.axis("off")

plt.tight_layout()
plt.savefig("outputs/figures/odisha_pillars_small_multiples.png", bbox_inches="tight")
plt.close()

# 3. 5-Year Trajectory Dumbbell Chart (NFHS-4 -> NFHS-5)
rdi_sorted = rdi.sort_values("RDI_PCA", ascending=True)
fig, ax = plt.subplots(figsize=(11, 9.5), dpi=300)

ax.hlines(y=rdi_sorted["District"], xmin=rdi_sorted["RDI_NFHS4"], xmax=rdi_sorted["RDI_PCA"], color="#888888", alpha=0.7, linewidth=2)
ax.scatter(rdi_sorted["RDI_NFHS4"], rdi_sorted["District"], color="#d95f02", label="Baseline (NFHS-4)", s=55, zorder=3)
ax.scatter(rdi_sorted["RDI_PCA"], rdi_sorted["District"], color="#1b9e77", label="Current (NFHS-5)", s=65, zorder=4)

ax.set_xlabel("Composite Rural Development Index (0–100)", fontsize=11, fontweight="bold")
ax.set_title("5-Year Rural Development Trajectory Across Odisha's 30 Districts", fontsize=13, fontweight="bold", pad=12)
ax.grid(axis="x", linestyle="--", alpha=0.4)
ax.legend(loc="lower right", fontsize=10)

plt.tight_layout()
plt.savefig("outputs/figures/odisha_rdi_trajectory.png", bbox_inches="tight")
plt.close()
print("Saved all 3 high-resolution figures to outputs/figures/")
