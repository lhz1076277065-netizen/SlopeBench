from __future__ import annotations
from pathlib import Path
import pandas as pd
from .config import DEFAULT_SAMPLE_DIR

def load_csv(path: str | Path) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Input file not found: {p}")
    return pd.read_csv(p)

def load_sample_bundle(sample_dir: str | Path | None = None) -> dict[str, pd.DataFrame]:
    base = Path(sample_dir) if sample_dir else DEFAULT_SAMPLE_DIR
    return {
        "solver_labels": load_csv(base / "sample_solver_labels.csv"),
        "benchmarks": load_csv(base / "sample_benchmark_records.csv"),
        "transfer": load_csv(base / "sample_feature_complete_transfer.csv"),
        "physical": load_csv(base / "sample_physical_check_grid.csv"),
        "conformal": load_csv(base / "sample_conformal_calibration.csv"),
    }
