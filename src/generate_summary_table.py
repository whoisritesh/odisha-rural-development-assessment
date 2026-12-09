import pandas as pd

rdi = pd.read_csv("data/processed/odisha_rdi_results.csv")
weights = pd.read_csv("outputs/reports/pca_indicator_weights.csv")

print("=== PCA INDICATOR WEIGHTS ===")
print(weights.to_string(index=False))

print("\n=== FULL 30-DISTRICT RDI RANKING ===")
cols = ["Rank_PCA", "District", "RDI_PCA", "RDI_Gain_5Yr", "Pillar_Infrastructure", "Pillar_Education_Social", "Pillar_Healthcare", "Pillar_Nutrition", "Development_Tier"]
print(rdi[cols].round(2).to_string(index=False))
