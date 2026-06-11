import pandas as pd

def physical_violation_summary(df: pd.DataFrame) -> dict:
    work = df.copy()
    work["violation"] = work["violation"].astype(bool)
    return {
        "checks": int(len(work)),
        "violations": int(work["violation"].sum()),
        "violation_rate": float(work["violation"].mean() if len(work) else 0.0),
    }

def by_variable(df: pd.DataFrame) -> pd.DataFrame:
    return df.groupby("variable")["violation"].mean().reset_index(name="violation_rate")
