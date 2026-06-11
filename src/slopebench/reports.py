from pathlib import Path
import pandas as pd
from .utils import write_text

def make_markdown_report(out_dir: str | Path, sections: dict) -> Path:
    out = Path(out_dir)
    lines = ["# SlopeBench Reproducibility Report", ""]
    for title, body in sections.items():
        lines += [f"## {title}", "", str(body), ""]
    return write_text(out / "slopebench_report.md", "\n".join(lines))

def make_html_report(out_dir: str | Path) -> Path:
    md = (Path(out_dir) / "slopebench_report.md").read_text(encoding="utf-8")
    html = "<html><body><pre>" + md.replace("&", "&amp;").replace("<", "&lt;") + "</pre></body></html>"
    return write_text(Path(out_dir) / "slopebench_report.html", html)

def make_docx_report(out_dir: str | Path) -> Path:
    from docx import Document
    out = Path(out_dir)
    doc = Document()
    doc.add_heading("SlopeBench Reproducibility Report", level=1)
    doc.add_paragraph((out / "slopebench_report.md").read_text(encoding="utf-8")[:4000])
    path = out / "slopebench_report.docx"
    doc.save(path)
    return path
