import pandas as pd
import sys
sys.path.append("src")
from clean_districts import standardize_districts, ODISHA_DISTRICTS

df = pd.read_csv("data/raw/NFHS-5-Districts.csv")
od = df[df["State"].str.lower().str.contains("odisha", na=False)].copy()

print(f"Total Odisha rows: {len(od)}")
print(f"Unique raw districts: {od['District'].nunique()}")

# Verify standardization across all 30 districts
dist_check = standardize_districts(od[["District"]].drop_duplicates(), "District")
print(f"Standardized count: {len(dist_check)} / {len(ODISHA_DISTRICTS)}")

# List all unique indicators available for Odisha
indicators = od["Indicator"].dropna().unique()
print(f"\nTotal indicators available: {len(indicators)}")
for i, ind in enumerate(indicators, 1):
    print(f"{i:3d}. {ind}")
