import os
from pathlib import Path
from datetime import datetime


BASE_TEMP = Path("temp")  # relative to project root
UPLOADS_DIR = BASE_TEMP / "uploads"
OUTPUTS_DIR = BASE_TEMP / "outputs"


def ensure_dirs():
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def timestamped_filename(prefix: str, original_name: str) -> str:
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    name = Path(original_name).stem
    ext = Path(original_name).suffix or ".docx"
    return f"{prefix}_{name}_{ts}{ext}"
