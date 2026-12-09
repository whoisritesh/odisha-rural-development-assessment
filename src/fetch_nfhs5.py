import urllib.request
import json
import pandas as pd
from clean_districts import standardize_districts

# Inspect files in pratapvardhan/NFHS-5 repository
api_url = "https://api.github.com/repos/pratapvardhan/NFHS-5/contents/"
req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=15) as resp:
    files = json.loads(resp.read().decode())

print("Repository files:")
for f in files:
    if f["name"].endswith(".csv"):
        print(f" - {f['name']} ({f['size']} bytes) -> {f['download_url']}")

# Download the main district-level CSV
csv_files = [f for f in files if f["name"].endswith(".csv") and "district" in f["name"].lower()]
if not csv_files:
    csv_files = [f for f in files if f["name"].endswith(".csv")]

target = csv_files[0]
raw_out = f"data/raw/{target['name']}"
print(f"\nDownloading {target['name']} to {raw_out} ...")
urllib.request.urlretrieve(target["download_url"], raw_out)

df = pd.read_csv(raw_out)
print(f"Loaded shape: {df.shape}")
print("Columns:", list(df.columns[:10]))
