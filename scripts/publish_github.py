from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from docx import Document
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
OWNER = "lhz1076277065-netizen"
REPO = "SlopeBench"
REPO_FULL = f"{OWNER}/{REPO}"
REPO_URL = f"https://github.com/{REPO_FULL}"
DOCS_URL = f"{REPO_URL}#readme"
GITHUB_PLACEHOLDER = "[" + "PUBLIC GITHUB " + "URL REQUIRED" + "]"
GITHUB_DOCS_PLACEHOLDER = "[" + "PUBLIC GITHUB " + "DOCS URL REQUIRED" + "]"


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        cmd,
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env=os.environ.copy(),
    )
    print("$ " + " ".join(cmd))
    if proc.stdout.strip():
        print(proc.stdout)
    if check and proc.returncode != 0:
        raise SystemExit(proc.returncode)
    return proc


def require_gh() -> None:
    if shutil.which("gh") is None:
        raise SystemExit("GitHub CLI is not on PATH. Install it, then rerun this script.")
    run(["gh", "auth", "status"])


def create_or_verify_repo() -> None:
    view = run(["gh", "repo", "view", REPO_FULL, "--json", "url,visibility"], check=False)
    if view.returncode != 0:
        run([
            "gh",
            "repo",
            "create",
            REPO_FULL,
            "--public",
            "--description",
            "Open-source software for reproducible slope-stability surrogate benchmarking and false-safe diagnostics.",
            "--confirm",
        ])
    meta = run(["gh", "repo", "view", REPO_FULL, "--json", "url,visibility"])
    data = json.loads(meta.stdout)
    if data.get("visibility", "").upper() != "PUBLIC":
        raise SystemExit(f"Repository exists but is not public: {REPO_FULL}")


def replace_text_file(path: Path) -> bool:
    text = path.read_text(encoding="utf-8", errors="ignore")
    new = (
        text.replace(GITHUB_PLACEHOLDER, REPO_URL)
        .replace(GITHUB_DOCS_PLACEHOLDER, DOCS_URL)
    )
    if new != text:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def replace_docx(path: Path) -> bool:
    doc = Document(path)
    changed = False

    def update_paragraph(paragraph):
        nonlocal changed
        if not paragraph.runs:
            return
        full = "".join(run.text for run in paragraph.runs)
        new = (
            full.replace(GITHUB_PLACEHOLDER, REPO_URL)
            .replace(GITHUB_DOCS_PLACEHOLDER, DOCS_URL)
        )
        if new != full:
            for run in paragraph.runs:
                run.text = ""
            paragraph.runs[0].text = new
            changed = True

    for paragraph in doc.paragraphs:
        update_paragraph(paragraph)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    update_paragraph(paragraph)
    if changed:
        doc.save(path)
    return changed


def replace_xlsx(path: Path) -> bool:
    wb = load_workbook(path)
    changed = False
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str):
                    new = (
                        cell.value.replace(GITHUB_PLACEHOLDER, REPO_URL)
                        .replace(GITHUB_DOCS_PLACEHOLDER, DOCS_URL)
                    )
                    if new != cell.value:
                        cell.value = new
                        changed = True
    if changed:
        wb.save(path)
    return changed


def replace_placeholders() -> None:
    changed = []
    text_suffixes = {".md", ".json", ".cff", ".toml", ".yml", ".txt", ".py"}
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if ".git" in path.parts or rel.startswith("validation/pytest_tmp/"):
            continue
        if rel == "validation/validate_softwarex_package.py" or rel == "scripts/publish_github.py":
            continue
        if path.suffix.lower() in text_suffixes and replace_text_file(path):
            changed.append(path.relative_to(ROOT).as_posix())
        elif path.suffix.lower() == ".docx" and replace_docx(path):
            changed.append(path.relative_to(ROOT).as_posix())
        elif path.suffix.lower() == ".xlsx" and replace_xlsx(path):
            changed.append(path.relative_to(ROOT).as_posix())
    print("Updated placeholders in:")
    for item in changed:
        print(f"- {item}")
    (ROOT / "outputs" / "GITHUB_REPOSITORY_REQUIRED_BEFORE_SUBMISSION.md").write_text(
        "# GitHub Repository Confirmed\n\n"
        f"Public GitHub repository: {REPO_URL}\n\n"
        "All SoftwareX GitHub URL placeholders have been replaced before submission.\n",
        encoding="utf-8",
    )


def validate_package() -> None:
    run([sys.executable, "validation/validate_softwarex_package.py"])
    status = json.loads((ROOT / "outputs/SOFTWAREX_FINAL_STATUS.json").read_text(encoding="utf-8"))
    print("Final validation status:", status["final_status"])
    if status["final_status"] == "PASS WITH " + "GITHUB URL REQUIRED ONLY":
        raise SystemExit("GitHub URL replacement did not complete.")
    if status["final_status"].startswith("FAIL"):
        raise SystemExit(status["final_status"])


def rebuild_zip() -> None:
    zip_path = ROOT / "outputs" / "SOFTWAREX_SUBMISSION_PACKAGE.zip"
    if zip_path.exists():
        zip_path.unlink()
    include_roots = [
        "README.md",
        "LICENSE",
        "CITATION.cff",
        "codemeta.json",
        "pyproject.toml",
        "requirements.txt",
        "environment.yml",
        "src",
        "tests",
        "examples",
        "docs",
        "data",
        "manuscript",
        "figures",
        "tables",
        "validation",
        "scripts",
        "README_FOR_SOFTWAREX_SUBMISSION.md",
    ]
    include_files = [
        "outputs/GITHUB_REPOSITORY_REQUIRED_BEFORE_SUBMISSION.md",
        "outputs/ZENODO_VERSION_UPDATE_NOTE.md",
        "outputs/SOFTWAREX_FINAL_STATUS.json",
    ]
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in include_roots:
            path = ROOT / item
            if path.is_file():
                zf.write(path, path.relative_to(ROOT).as_posix())
            elif path.is_dir():
                for file in path.rglob("*"):
                    if not file.is_file():
                        continue
                    rel = file.relative_to(ROOT).as_posix()
                    if rel.startswith("validation/render_manuscript/"):
                        continue
                    if rel.startswith("validation/pytest_tmp/"):
                        continue
                    zf.write(file, rel)
        for item in include_files:
            path = ROOT / item
            if path.exists():
                zf.write(path, path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(zip_path) as zf:
        bad = zf.testzip()
    if bad is not None:
        raise SystemExit(f"ZIP integrity failed at {bad}")
    print(f"Rebuilt {zip_path}")


def init_commit_push() -> None:
    if not (ROOT / ".git").exists():
        run(["git", "init", "-b", "main"])
    run(["git", "config", "user.name", "Hongzhi Lu"])
    run(["git", "config", "user.email", "lhz1076277065@gmail.com"])
    remote = run(["git", "remote"], check=False).stdout.split()
    if "origin" in remote:
        run(["git", "remote", "set-url", "origin", f"{REPO_URL}.git"])
    else:
        run(["git", "remote", "add", "origin", f"{REPO_URL}.git"])
    run(["git", "add", "."])
    diff = run(["git", "diff", "--cached", "--quiet"], check=False)
    if diff.returncode != 0:
        run(["git", "commit", "-m", "Initial SoftwareX SlopeBench package"])
    else:
        print("No staged changes to commit.")
    run(["git", "push", "-u", "origin", "main"])


def main() -> None:
    if os.environ.get("SLOPEBENCH_REPO_ALREADY_CREATED") != "1":
        require_gh()
        create_or_verify_repo()
    replace_placeholders()
    validate_package()
    rebuild_zip()
    init_commit_push()
    print(f"Published: {REPO_URL}")


if __name__ == "__main__":
    main()
