from pathlib import Path
import json
import subprocess
import sys
import pandas as pd
import slopebench
from slopebench.data import load_sample_bundle
from slopebench.schemas import validate_solver_labels, validate_transfer
from slopebench.features import add_engineered_features
from slopebench.benchmark_recovery import recovery_counts
from slopebench.transfer import transfer_summary
from slopebench.physical_consistency import physical_violation_summary
from slopebench.conformal import conformal_summary
from slopebench.negative_transfer import negative_transfer_report
from slopebench.reports import make_markdown_report, make_html_report, make_docx_report

ROOT = Path(__file__).resolve().parents[1]

def test_import():
    assert slopebench.__version__ == "1.0.0"

def test_cli_help():
    out = subprocess.run([sys.executable, "-m", "slopebench.cli", "--help"], cwd=ROOT, text=True, capture_output=True)
    assert out.returncode == 0
    assert "validate-data" in out.stdout

def test_sample_data():
    bundle = load_sample_bundle(ROOT / "data/sample")
    assert len(bundle["solver_labels"]) >= 10

def test_schema():
    bundle = load_sample_bundle(ROOT / "data/sample")
    assert validate_solver_labels(bundle["solver_labels"])["valid"]
    assert validate_transfer(bundle["transfer"])["valid"]

def test_features():
    df = add_engineered_features(load_sample_bundle(ROOT / "data/sample")["solver_labels"])
    assert "tan_phi" in df.columns

def test_benchmark_recovery():
    counts = recovery_counts(load_sample_bundle(ROOT / "data/sample")["benchmarks"])
    assert counts["counted"] >= 1
    assert counts["rejected"] >= 1

def test_transfer():
    summary = transfer_summary(load_sample_bundle(ROOT / "data/sample")["transfer"])
    assert summary["feature_complete_records"] >= 5

def test_physical_consistency():
    summary = physical_violation_summary(load_sample_bundle(ROOT / "data/sample")["physical"])
    assert "violation_rate" in summary

def test_conformal():
    summary = conformal_summary(load_sample_bundle(ROOT / "data/sample")["conformal"])
    assert summary["q"] >= 0

def test_negative_transfer():
    df = load_sample_bundle(ROOT / "data/sample")["solver_labels"].drop(columns=["solver"])
    report = negative_transfer_report(df)
    assert report["label_provenance_warning"]

def test_report_generation(tmp_path):
    md = make_markdown_report(tmp_path, {"demo": "ok"})
    html = make_html_report(tmp_path)
    docx = make_docx_report(tmp_path)
    assert md.exists() and html.exists() and docx.exists()

def test_no_personal_paths():
    needles = ["C:" + "/Users/", "C:" + "\\\\" + "Users" + "\\\\", "D:" + "/UserData/", "D:" + "\\\\" + "UserData" + "\\\\"]
    for path in list(ROOT.rglob("*.py")) + list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.json")) + list(ROOT.rglob("*.txt")):
        if "validation" in path.parts and path.name.endswith("_report.txt"):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        assert not any(n in text for n in needles), path

def test_required_metadata_files():
    for rel in ["LICENSE", "CITATION.cff", "codemeta.json", "pyproject.toml", "requirements.txt", "environment.yml"]:
        assert (ROOT / rel).exists()
