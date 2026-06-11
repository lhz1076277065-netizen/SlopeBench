import pandas as pd

def feature_complete_transfer(df: pd.DataFrame) -> pd.DataFrame:
    complete = df[df["feature_complete"].astype(bool)].copy()
    complete["decision_match_fs1"] = (complete["published_fs"] >= 1.0) == (complete["lower_bound_fs"] >= 1.0)
    complete["decision_match_fs12"] = (complete["published_fs"] >= 1.2) == (complete["lower_bound_fs"] >= 1.2)
    complete["abs_error_surrogate"] = (complete["published_fs"] - complete["surrogate_fs"]).abs()
    return complete

def transfer_summary(df: pd.DataFrame) -> dict:
    complete = feature_complete_transfer(df)
    return {
        "feature_complete_records": int(len(complete)),
        "fs1_matches": int(complete["decision_match_fs1"].sum()),
        "fs12_matches": int(complete["decision_match_fs12"].sum()),
    }
