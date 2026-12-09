import urllib.request
import geopandas as gpd
from clean_districts import standardize_districts

URLS = [
    "https://raw.githubusercontent.com/datameet/maps/master/States/Odisha/odisha_districts.geojson",
    "https://raw.githubusercontent.com/geohacker/india/master/district/india_district.geojson",
]

raw_path = "data/raw/india_or_odisha_raw.geojson"
for url in URLS:
    try:
        print(f"Fetching {url} ...")
        urllib.request.urlretrieve(url, raw_path)
        gdf = gpd.read_file(raw_path)
        if len(gdf) > 0:
            print(f"Downloaded {len(gdf)} features. Columns: {list(gdf.columns)}")
            break
    except Exception as e:
        print(f"Failed ({e}), trying fallback...")

# Filter to Odisha if full India GeoJSON was downloaded
state_cols = [c for c in gdf.columns if c.lower() in ("st_nm", "state", "name_1", "statename")]
if state_cols and len(gdf) > 35:
    gdf = gdf[gdf[state_cols[0]].str.lower().str.contains("odisha|orissa", na=False)].copy()

# Identify district column
dist_cols = [c for c in gdf.columns if c.lower() in ("district", "dist_name", "name_2", "dtname", "name")]
dist_col = dist_cols[0]

# Standardize and validate 30 districts
gdf["clean_key"] = gdf[dist_col].astype(str).str.strip().str.lower().str.replace(r"[^a-z]", "", regex=True)
from clean_districts import DISTRICT_ALIAS_MAP, ODISHA_DISTRICTS
gdf["District"] = gdf["clean_key"].map(DISTRICT_ALIAS_MAP)
gdf = gdf.dropna(subset=["District"]).dissolve(by="District", as_index=False)[["District", "geometry"]]

missing = set(ODISHA_DISTRICTS) - set(gdf["District"])
print(f"Saved {len(gdf)} standardized Odisha districts. Missing: {missing}")
gdf.to_file("data/processed/odisha_districts.geojson", driver="GeoJSON")
