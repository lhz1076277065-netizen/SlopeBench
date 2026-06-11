import numpy as np
import pandas as pd

def conformal_summary(df: pd.DataFrame, alpha: float = 0.05) -> dict:
    residual = (df["y_true"] - df["y_pred"]).abs()
    q = float(np.quantile(residual, 1 - alpha))
    work = df.copy()
    work["lower_bound"] = work["y_pred"] - q
    coverage = float(((work["y_true"] >= work["lower_bound"]) & (work["y_true"] <= work["y_pred"] + q)).mean())
    false_safe_1 = float(((work["y_true"] < 1.0) & (work["lower_bound"] >= 1.0)).mean())
    false_safe_12 = float(((work["y_true"] < 1.2) & (work["lower_bound"] >= 1.2)).mean())
    return {"q": q, "coverage": coverage, "false_safe_fs1": false_safe_1, "false_safe_fs12": false_safe_12, "rows": int(len(work))}

def add_bounds(df: pd.DataFrame, alpha: float = 0.05) -> pd.DataFrame:
    q = conformal_summary(df, alpha)["q"]
    out = df.copy()
    out["lower_bound"] = out["y_pred"] - q
    out["upper_bound"] = out["y_pred"] + q
    return out
