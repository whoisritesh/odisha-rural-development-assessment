import urllib.request
import json
import pandas as pd
import sys
sys.path.append("src")
from clean_districts import standardize_districts, ODISHA_DISTRICTS

# Inspect files in SaiSiddhardhaKalla/NFHS
api_url = "https://api.github.com/repos/SaiSiddhardhaKalla/NFHS/contents/"
req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15) as resp:
    files = json.loads(resp.read().decode())

for f in files:
    if f["name"].endswith(".csv"):
        print(f" - {f['name']} ({f['size']} bytes)")

# Download India.csv (complete 707-district dataset including Phase 2 Odisha)
india_file = [f for f in files if f["name"] == "India.csv"][0]
raw_out = "data/raw/NFHS5_India_All_Districts.csv"
print(f"\nDownloading {india_file['name']} to {raw_out} ...")
urllib.request.urlretrieve(india_file["download_url"], raw_out)

df = pd.read_csv(raw_out)
print(f"Total rows: {len(df)} | Columns: {list(df.columns)}")

state_col = [c for c in df.columns if "state" in c.lower()][0]
od = df[df[state_col].astype(str).str.lower().str.contains("odisha|orissa", na=False)].copy()
print(f"Odisha rows found: {len(od)}")

dist_col = [c for c in od.columns if "district" in c.lower()][0]
dist_check = standardize_districts(od[[dist_col]].drop_duplicates(), dist_col)
print(f"Standardized Odisha districts: {len(dist_check)} / {len(ODISHA_DISTRICTS)}")
