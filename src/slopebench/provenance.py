from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
from .utils import write_json

def write_provenance(out_dir: str | Path, command: str, inputs: list[str], outputs: list[str]) -> Path:
    return write_json(Path(out_dir) / "provenance.json", {
        "software": "SlopeBench",
        "version": "1.0.0",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "command": command,
        "inputs": inputs,
        "outputs": outputs,
    })
