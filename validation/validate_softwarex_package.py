from __future__ import annotations
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GITHUB_PLACEHOLDER = "[" + "PUBLIC GITHUB " + "URL REQUIRED" + "]"
GITHUB_DOCS_PLACEHOLDER = "[" + "PUBLIC GITHUB " + "DOCS URL REQUIRED" + "]"
EXPECTED_GITHUB_URL = "https://github.com/lhz1076277065-netizen/SlopeBench"
REQUIRED = [
    "README.md", "LICENSE", "CITATION.cff", "codemeta.json", "pyproject.toml",
    "requirements.txt", "environment.yml", "src/slopebench", "tests", "examples",
    "docs", "data/sample", "data/metadata", "manuscript/SoftwareX_manuscript.docx",
    "manuscript/SoftwareX_cover_letter.docx", "manuscript/SoftwareX_highlights.docx",
]
FORBIDDEN = [
    "design-grade prediction", "automatic slope design", "certified safety",
    "guaranteed acceptance", "IJOG Technical Paper", "core geomechanics novelty",
    "state-of-the-art AI", "advisor", "supervisor", "coauthor", "Ph.D.", "phone",
    "human authors"
]
NEGATED_ALLOWED = [
    "not a final design tool", "not a design tool", "does not provide field validation",
    "does not claim proprietary commercial software validation",
    "not a replacement for project-specific LEM/FEM", "does not replace project-specific LEM/FEM"
]

def read(path):
    return path.read_text(encoding="utf-8", errors="ignore")

def word_count_docx(path):
    from docx import Document
    text = "\n".join(p.text for p in Document(path).paragraphs)
    return len(re.findall(r"\b[\w./<>=%-]+\b", text)), text

def highlights_ok(path):
    from docx import Document
    items = [p.text.strip() for p in Document(path).paragraphs if p.text.strip() and p.text.strip() != "Highlights"]
    return 3 <= len(items) <= 5 and all(len(i) <= 85 for i in items), items

def risk_scan():
    rows = []
    files = list(ROOT.glob("README.md")) + list((ROOT / "docs").glob("*.md")) + list((ROOT / "examples").glob("*.py"))
    files += [ROOT / "manuscript/SoftwareX_cover_letter.docx"]
    from docx import Document
    for f in files:
        if f.suffix == ".docx":
            lines = [p.text for p in Document(f).paragraphs]
        else:
            lines = read(f).splitlines()
        for i, line in enumerate(lines, 1):
            lower = line.lower()
            for term in FORBIDDEN + ["field validation", "commercial software validation", "final design tool", "replace LEM/FEM", "replacement for LEM/FEM"]:
                if term.lower() in lower:
                    allowed = any(a.lower() in lower for a in NEGATED_ALLOWED)
                    rows.append({
                        "term": term, "file": str(f.relative_to(ROOT)), "line": i,
                        "context": line.strip(), "classification": "allowed_negation" if allowed else "hard_fail",
                        "action_taken": "retained as limitation" if allowed else "requires removal"
                    })
    out = ROOT / "validation/risk_terms_scan.csv"
    out.write_text("term,file,line,context,classification,action_taken\n" + "\n".join(
        f"{r['term']},{r['file']},{r['line']},\"{r['context'].replace(chr(34), chr(39))}\",{r['classification']},{r['action_taken']}" for r in rows
    ), encoding="utf-8")
    return rows

def main():
    checks = []
    add = lambda name, ok, obs="": checks.append({"check": name, "status": "PASS" if ok else "FAIL", "observed": obs})
    for rel in REQUIRED:
        add(f"exists_{rel}", (ROOT / rel).exists(), rel)
    text_files = list(ROOT.rglob("*.py")) + list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.json")) + list(ROOT.rglob("*.toml")) + list(ROOT.rglob("*.yml")) + list(ROOT.rglob("*.txt"))
    personal_hits = []
    personal_needles = ["C:" + "/Users/", "C:" + "\\" + "Users" + "\\", "D:" + "/UserData/", "D:" + "\\" + "UserData" + "\\"]
    for f in text_files:
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith("validation/pytest_tmp/") or rel in {
            "validation/pytest_report.txt",
            "validation/cli_reproduce_smoke_report.txt",
            "validation/cli_smoke_test_report.md",
            "validation/softwarex_validation_report.md",
        }:
            continue
        s = read(f)
        if any(n in s for n in personal_needles):
            personal_hits.append(rel)
    add("no_personal_absolute_paths", not personal_hits, personal_hits)
    add("no_old_ijog_manuscript_or_rejection_letter", not any("IJOG" in p.name or "rejection" in p.name.lower() for p in ROOT.rglob("*")), "filename scan")
    pytest_tmp = ROOT / "validation" / "pytest_tmp"
    pytest_tmp.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["TEMP"] = str(pytest_tmp)
    env["TMP"] = str(pytest_tmp)
    env["PYTHONPATH"] = str(ROOT / "src") + os.pathsep + env.get("PYTHONPATH", "")
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q", "--basetemp", str(pytest_tmp)], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120, env=env)
    (ROOT / "validation/pytest_report.txt").write_text(proc.stdout, encoding="utf-8")
    add("pytest_passes", proc.returncode == 0, proc.stdout[-500:])
    help_proc = subprocess.run([sys.executable, "-m", "slopebench.cli", "--help"], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30, env=env)
    (ROOT / "validation/cli_smoke_test_report.md").write_text(help_proc.stdout, encoding="utf-8")
    add("cli_help_works", help_proc.returncode == 0 and "validate-data" in help_proc.stdout)
    wc, manuscript_text = word_count_docx(ROOT / "manuscript/SoftwareX_manuscript.docx")
    abstract = re.search(r"Abstract\s+(.*?)\s+Keywords:", manuscript_text, re.S)
    awc = len(re.findall(r"\b[\w./<>=%-]+\b", abstract.group(1))) if abstract else 999
    (ROOT / "validation/manuscript_word_count_report.md").write_text(f"word_count: {wc}\nabstract_word_count: {awc}\n", encoding="utf-8")
    add("manuscript_word_count_le_3000", wc <= 3000, wc)
    add("abstract_le_250", awc <= 250, awc)
    ok_h, h_items = highlights_ok(ROOT / "manuscript/SoftwareX_highlights.docx")
    add("highlights_3_to_5_and_le_85_chars", ok_h, h_items)
    add("code_metadata_table_present", "Table 1. Code metadata" in manuscript_text)
    add("software_metadata_table_present", "Table 2. Software metadata" in manuscript_text)
    add("numbered_references", bool(re.search(r"\[1\].*\[2\]", manuscript_text, re.S)))
    add("zenodo_doi_present", "10.5281/zenodo.20516102" in manuscript_text)
    risk_rows = risk_scan()
    hard = [r for r in risk_rows if r["classification"] == "hard_fail"]
    add("risk_scan_no_hard_fail", not hard, hard)
    add("license_exists_and_mit", "MIT License" in read(ROOT / "LICENSE"))
    github_sources = read(ROOT / "README.md") + read(ROOT / "codemeta.json") + manuscript_text
    github_missing = (
        GITHUB_PLACEHOLDER in github_sources
        or GITHUB_DOCS_PLACEHOLDER in github_sources
        or EXPECTED_GITHUB_URL not in github_sources
    )
    (ROOT / "validation/github_requirement_check.md").write_text("Public GitHub URL is required before SoftwareX submission.\n" if github_missing else "Public GitHub URL present.\n", encoding="utf-8")
    add("public_github_url_present", not github_missing, "missing" if github_missing else "present")
    zip_path = ROOT / "outputs/SOFTWAREX_SUBMISSION_PACKAGE.zip"
    if zip_path.exists():
        with zipfile.ZipFile(zip_path) as z:
            bad = z.testzip()
        add("zip_testzip_none", bad is None, bad)
    else:
        add("zip_exists", False)
    status = "READY FOR SOFTWAREX SUBMISSION"
    if any(c["status"] == "FAIL" and c["check"] != "public_github_url_present" for c in checks):
        status = "FAIL - SOFTWAREX PACKAGE NOT READY"
    elif github_missing:
        status = "PASS WITH " + "GITHUB URL REQUIRED ONLY"
    report = {"final_status": status, "checks": checks}
    (ROOT / "validation/softwarex_validation_report.md").write_text("# SoftwareX Validation Report\n\nFinal status: " + status + "\n\n" + "\n".join(f"- {c['check']}: {c['status']} ({c['observed']})" for c in checks), encoding="utf-8")
    (ROOT / "outputs/SOFTWAREX_FINAL_STATUS.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if status != "FAIL - SOFTWAREX PACKAGE NOT READY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
