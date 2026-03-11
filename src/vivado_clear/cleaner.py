from pathlib import Path

from .models import CleanResult, Tier
from .reporter import summarize_classifications
from .scanner import scan_project


def clean_project(
    project_dir: Path,
    *,
    dry_run: bool = True,
    confirmed: bool = False,
) -> CleanResult:
    classifications = scan_project(project_dir)
    summary = summarize_classifications(classifications)

    if dry_run:
        return CleanResult(summary=summary, deleted_files=0, deleted_bytes=0)

    if not confirmed:
        raise ValueError("Refusing to delete without confirmation.")

    deleted_files = 0
    deleted_bytes = 0
    failed_files = 0
    for classification in classifications:
        if classification.tier is not Tier.DELETABLE:
            continue

        try:
            classification.path.unlink(missing_ok=True)
        except OSError:
            failed_files += 1
            continue

        deleted_files += 1
        deleted_bytes += classification.size_bytes
        _prune_empty_parents(classification.path.parent, stop_at=project_dir)

    return CleanResult(
        summary=summary,
        deleted_files=deleted_files,
        deleted_bytes=deleted_bytes,
        failed_files=failed_files,
    )


def _prune_empty_parents(path: Path, *, stop_at: Path) -> None:
    current = path
    while current != stop_at and current.exists():
        try:
            current.rmdir()
        except OSError:
            return
        current = current.parent