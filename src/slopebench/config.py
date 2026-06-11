from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SAMPLE_DIR = PACKAGE_ROOT / "data" / "sample"
DEFAULT_OUTPUT_DIR = PACKAGE_ROOT / "outputs"
VERSION = "1.0.0"
REQUIRED_SOLVER_COLUMNS = ["case_id", "H", "beta_deg", "gamma", "c", "phi_deg", "ru", "q", "water_table_ratio", "kh", "FS", "solver", "status"]
REQUIRED_TRANSFER_COLUMNS = ["case_id", "published_fs", "local_solver_fs", "surrogate_fs", "lower_bound_fs", "feature_complete", "missing_fields"]
