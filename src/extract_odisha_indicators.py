import pandas as pd
import sys
sys.path.append("src")
from clean_districts import standardize_districts

df = pd.read_csv("data/raw/NFHS5_India_All_Districts.csv", low_memory=False)
od = df[df["State"].astype(str).str.lower().str.contains("odisha|orissa", na=False)].copy()

# Standardize district names
from clean_districts import DISTRICT_ALIAS_MAP
od["clean_key"] = od["District"].astype(str).str.strip().str.lower().str.replace(r"[^a-z]", "", regex=True)
od["District"] = od["clean_key"].map(DISTRICT_ALIAS_MAP)
od = od.dropna(subset=["District"]).drop(columns=["clean_key"])

# Convert NFHS 5 and NFHS 4 values to numeric (strip symbols like *, (), etc.)
for col in ["NFHS 5", "NFHS 4"]:
    od[col] = (
        od[col].astype(str)
        .str.replace(r"[*(),%]", "", regex=True)
        .str.strip()
    )
    od[col] = pd.to_numeric(od[col], errors="coerce")

od.to_csv("data/processed/odisha_nfhs5_long.csv", index=False)

summary = (
    od.groupby(["Category", "Indicator"], sort=False)
    .agg(valid_nfhs5=("NFHS 5", "count"), valid_nfhs4=("NFHS 4", "count"), mean_nfhs5=("NFHS 5", "mean"))
    .reset_index()
)

for idx, row in summary.iterrows():
    print(f"{idx+1:3d}. [{row['Category']}] {row['Indicator']} (N5={row['valid_nfhs5']}/30, Mean={row['mean_nfhs5']:.1f})")
