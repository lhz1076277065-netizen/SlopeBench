from __future__ import annotations
import pandas as pd
from .config import REQUIRED_SOLVER_COLUMNS, REQUIRED_TRANSFER_COLUMNS

def require_columns(df: pd.DataFrame, columns: list[str], name: str = "table") -> list[str]:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"{name} is missing required columns: {missing}")
    return columns

def validate_solver_labels(df: pd.DataFrame) -> dict:
    require_columns(df, REQUIRED_SOLVER_COLUMNS, "solver labels")
    ok = df["FS"].notna().all() and (df["status"].astype(str).str.len() > 0).all()
    return {"rows": int(len(df)), "required_columns": REQUIRED_SOLVER_COLUMNS, "valid": bool(ok)}

def validate_transfer(df: pd.DataFrame) -> dict:
    require_columns(df, REQUIRED_TRANSFER_COLUMNS, "transfer records")
    complete = df[df["feature_complete"].astype(bool)]
    ok = complete["missing_fields"].fillna("").astype(str).eq("").all()
    return {"rows": int(len(df)), "feature_complete_rows": int(len(complete)), "valid": bool(ok)}
