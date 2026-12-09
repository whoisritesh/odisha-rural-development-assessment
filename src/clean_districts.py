import pandas as pd
import numpy as np

# Official 30 Districts of Odisha (Standardized Master List)
ODISHA_DISTRICTS = [
    "Angul", "Balangir", "Balasore", "Bargarh", "Bhadrak",
    "Boudh", "Cuttack", "Deogarh", "Dhenkanal", "Gajapati",
    "Ganjam", "Jagatsinghpur", "Jajpur", "Jharsuguda", "Kalahandi",
    "Kandhamal", "Kendrapara", "Keonjhar", "Khordha", "Koraput",
    "Malkangiri", "Mayurbhanj", "Nabarangpur", "Nayagarh", "Nuapada",
    "Puri", "Rayagada", "Sambalpur", "Subarnapur", "Sundargarh"
]

# Mapping common government portal spelling variants to Master List
DISTRICT_ALIAS_MAP = {
    "anugul": "Angul",
    "angul": "Angul",
    "balangir": "Balangir",
    "bolangir": "Balangir",
    "baleshwar": "Balasore",
    "balasore": "Balasore",
    "bargarh": "Bargarh",
    "baragarh": "Bargarh",
    "bhadrak": "Bhadrak",
    "baudh": "Boudh",
    "boudh": "Boudh",
    "cuttack": "Cuttack",
    "debagarh": "Deogarh",
    "deogarh": "Deogarh",
    "dhenkanal": "Dhenkanal",
    "gajapati": "Gajapati",
    "ganjam": "Ganjam",
    "jagatsinghapur": "Jagatsinghpur",
    "jagatsinghpur": "Jagatsinghpur",
    "jajapur": "Jajpur",
    "jajpur": "Jajpur",
    "jharsuguda": "Jharsuguda",
    "kalahandi": "Kalahandi",
    "kandhamal": "Kandhamal",
    "phulbani": "Kandhamal",
    "kendrapara": "Kendrapara",
    "kendraparha": "Kendrapara",
    "kendujhar": "Keonjhar",
    "keonjhar": "Keonjhar",
    "khordha": "Khordha",
    "khurda": "Khordha",
    "koraput": "Koraput",
    "malkangiri": "Malkangiri",
    "mayurbhanj": "Mayurbhanj",
    "nabarangapur": "Nabarangpur",
    "nabarangpur": "Nabarangpur",
    "nowrangpur": "Nabarangpur",
    "nayagarh": "Nayagarh",
    "nuapada": "Nuapada",
    "nawapara": "Nuapada",
    "puri": "Puri",
    "rayagada": "Rayagada",
    "sambalpur": "Sambalpur",
    "sonepur": "Subarnapur",
    "subarnapur": "Subarnapur",
    "sundargarh": "Sundargarh",
    "sundergarh": "Sundargarh"
}

def standardize_districts(df: pd.DataFrame, district_col: str) -> pd.DataFrame:
    """Cleans and maps district names to the official 30-district master list."""
    df = df.copy()
    cleaned = (
        df[district_col]
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"[^a-z]", "", regex=True)
    )
    df["District"] = cleaned.map(DISTRICT_ALIAS_MAP)
    
    # Filter out state totals or invalid rows
    unmapped = df[df["District"].isna()][district_col].unique()
    if len(unmapped) > 0:
        print(f"[INFO] Dropped non-district rows: {unmapped}")
        
    df = df.dropna(subset=["District"]).drop_duplicates(subset=["District"])
    
    missing = set(ODISHA_DISTRICTS) - set(df["District"])
    if missing:
        print(f"[WARNING] Missing districts in dataset: {missing}")
        
    return df.sort_values("District").reset_index(drop=True)

def minmax_normalize(df: pd.DataFrame, cols: list, inverse_cols: list = None) -> pd.DataFrame:
    """
    Applies Min-Max scaling (0 to 1).
    inverse_cols: Negative indicators (e.g., stunting rate, infant mortality) where lower is better.
    """
    df = df.copy()
    inverse_cols = inverse_cols or []
    
    for col in cols:
        min_val, max_val = df[col].min(), df[col].max()
        if max_val == min_val:
            df[f"{col}_norm"] = 0.0
        elif col in inverse_cols:
            df[f"{col}_norm"] = (max_val - df[col]) / (max_val - min_val)
        else:
            df[f"{col}_norm"] = (df[col] - min_val) / (max_val - min_val)
            
    return df
