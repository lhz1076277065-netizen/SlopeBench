import pandas as pd

def negative_transfer_report(df: pd.DataFrame) -> dict:
    required = {"case_id", "H", "beta_deg", "gamma", "c", "phi_deg", "FS"}
    missing = sorted(required.difference(df.columns))
    return {
        "schema_missing": missing,
        "label_provenance_warning": bool(missing or "solver" not in df.columns),
        "message": "Dataset should not be treated as validation evidence unless schema and label provenance are complete.",
    }
