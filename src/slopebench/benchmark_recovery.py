import pandas as pd

def recovery_summary(df: pd.DataFrame) -> pd.DataFrame:
    group = df.groupby(["source", "status"], dropna=False).size().reset_index(name="n")
    return group.sort_values(["source", "status"]).reset_index(drop=True)

def recovery_counts(df: pd.DataFrame) -> dict:
    return {
        "candidates": int(len(df)),
        "counted": int((df["status"] == "counted").sum()),
        "rejected": int((df["status"] == "rejected").sum()),
        "attempted": int(df["local_attempted"].astype(bool).sum()),
        "feature_complete": int(df["feature_complete"].astype(bool).sum()),
    }
