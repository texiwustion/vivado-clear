import os
from pathlib import Path

from .classifier import classify_path
from .models import FileClassification
from .rules import SKIP_DIRS


def scan_project(project_dir: Path) -> list[FileClassification]:
    if not project_dir.exists():
        raise FileNotFoundError(f"Project directory not found: {project_dir}")

    if not project_dir.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {project_dir}")

    classifications: list[FileClassification] = []
    for dirpath, dirnames, filenames in os.walk(project_dir, topdown=True):
        # Prune directories we should never recurse into
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)

        for filename in sorted(filenames):
            file_path = Path(dirpath) / filename
            try:
                size_bytes = file_path.stat().st_size
            except OSError:
                continue

            classifications.append(classify_path(file_path, size_bytes=size_bytes))

    return classifications