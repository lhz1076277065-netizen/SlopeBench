from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
from .data import load_sample_bundle
from .schemas import validate_solver_labels, validate_transfer
from .benchmark_recovery import recovery_summary, recovery_counts
from .transfer import feature_complete_transfer, transfer_summary
from .physical_consistency import physical_violation_summary, by_variable
from .conformal import conformal_summary, add_bounds
from .negative_transfer import negative_transfer_report
from .reports import make_markdown_report, make_html_report, make_docx_report
from .plots import save_transfer_plot
from .provenance import write_provenance
from .utils import ensure_dir, write_json, write_text

def outdir(args):
    return ensure_dir(args.out)

def cmd_validate(args):
    bundle = load_sample_bundle(args.sample_dir)
    report = {"solver_labels": validate_solver_labels(bundle["solver_labels"]), "transfer": validate_transfer(bundle["transfer"])}
    write_json(outdir(args) / "data_validation.json", report)
    print("validated sample data")

def cmd_summarize(args):
    b = load_sample_bundle(args.sample_dir)
    summary = {"solver_label_rows": len(b["solver_labels"]), **recovery_counts(b["benchmarks"]), **transfer_summary(b["transfer"])}
    write_json(outdir(args) / "summary.json", summary)
    print(summary)

def cmd_benchmark(args):
    b = load_sample_bundle(args.sample_dir)
    summary = recovery_summary(b["benchmarks"])
    summary.to_csv(outdir(args) / "benchmark_recovery_summary.csv", index=False)
    write_text(outdir(args) / "benchmark_recovery_summary.md", summary.to_markdown(index=False))
    print("benchmark recovery summary written")

def cmd_transfer(args):
    b = load_sample_bundle(args.sample_dir)
    df = feature_complete_transfer(b["transfer"])
    df.to_csv(outdir(args) / "feature_complete_transfer.csv", index=False)
    save_transfer_plot(df, outdir(args) / "feature_complete_transfer.png")
    print(transfer_summary(b["transfer"]))

def cmd_physical(args):
    b = load_sample_bundle(args.sample_dir)
    by_variable(b["physical"]).to_csv(outdir(args) / "physical_consistency_by_variable.csv", index=False)
    write_json(outdir(args) / "physical_consistency_summary.json", physical_violation_summary(b["physical"]))
    print("physical consistency summary written")

def cmd_conformal(args):
    b = load_sample_bundle(args.sample_dir)
    metrics = conformal_summary(b["conformal"])
    write_json(outdir(args) / "conformal_metrics.json", metrics)
    add_bounds(b["conformal"]).to_csv(outdir(args) / "conformal_bounds.csv", index=False)
    print(metrics)

def cmd_negative(args):
    b = load_sample_bundle(args.sample_dir)
    report = negative_transfer_report(b["solver_labels"].drop(columns=["solver"]))
    write_json(outdir(args) / "negative_transfer_report.json", report)
    print(report["message"])

def cmd_report(args):
    b = load_sample_bundle(args.sample_dir)
    sections = {
        "Data": f"Solver-label rows: {len(b['solver_labels'])}",
        "Benchmark recovery": recovery_counts(b["benchmarks"]),
        "Transfer": transfer_summary(b["transfer"]),
        "Physical consistency": physical_violation_summary(b["physical"]),
        "Conformal diagnostics": conformal_summary(b["conformal"]),
    }
    make_markdown_report(outdir(args), sections)
    make_html_report(outdir(args))
    make_docx_report(outdir(args))
    print("report generated")

def cmd_reproduce(args):
    for fn in [cmd_validate, cmd_summarize, cmd_benchmark, cmd_transfer, cmd_physical, cmd_conformal, cmd_negative, cmd_report]:
        fn(args)
    write_provenance(outdir(args), "reproduce-sample", ["data/sample"], ["outputs"])
    print("sample reproduction complete")

def build_parser():
    p = argparse.ArgumentParser(prog="slopebench", description="Reproducible slope-stability surrogate benchmarking.")
    p.add_argument("--sample-dir", default=None)
    p.add_argument("--out", default="outputs/slopebench_run")
    sub = p.add_subparsers(dest="cmd")
    cmds = {
        "validate-data": cmd_validate,
        "summarize": cmd_summarize,
        "benchmark-recovery": cmd_benchmark,
        "transfer-check": cmd_transfer,
        "physical-check": cmd_physical,
        "conformal": cmd_conformal,
        "negative-transfer": cmd_negative,
        "make-report": cmd_report,
        "reproduce-sample": cmd_reproduce,
    }
    def add_common_args(parser):
        parser.add_argument("--sample-dir", default=argparse.SUPPRESS)
        parser.add_argument("--out", default=argparse.SUPPRESS)
    for name, fn in cmds.items():
        sp = sub.add_parser(name)
        add_common_args(sp)
        sp.set_defaults(func=fn)
    return p

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    args.func(args)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
