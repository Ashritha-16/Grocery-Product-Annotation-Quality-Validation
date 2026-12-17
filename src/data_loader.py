from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = ["product_name", "generic_name", "brand", "source_category", "ingredients", "packaging", "barcode", "source_product_type"]

def load_data(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}. Run python main.py --make-sample first.")
    df = pd.read_csv(path, dtype={"barcode": "string"}, keep_default_na=True)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Input is missing required normalized columns: {missing}. See README for schema.")
    for col in REQUIRED_COLUMNS:
        df[col] = df[col].fillna("").astype(str).str.strip()
    df.insert(0, "record_id", [f"REC{i:05d}" for i in range(1, len(df)+1)])
    return df
