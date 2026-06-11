import pandas as pd

def scenario_table() -> pd.DataFrame:
    return pd.DataFrame([
        {"scenario": "dry_stable", "screening_probability": 0.00},
        {"scenario": "near_limit", "screening_probability": 0.92},
        {"scenario": "rainfall", "screening_probability": 0.99},
        {"scenario": "seismic", "screening_probability": 0.48},
    ])
