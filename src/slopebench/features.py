import pandas as pd

def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["tan_phi"] = out["phi_deg"].apply(lambda x: __import__("math").tan(__import__("math").radians(x)))
    out["surcharge_ratio"] = out["q"] / (out["gamma"] * out["H"]).replace(0, __import__("numpy").nan)
    out["water_loading_index"] = out["ru"] + out["water_table_ratio"]
    return out
