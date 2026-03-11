from .models import FileClassification, Summary, Tier


def summarize_classifications(classifications: list[FileClassification]) -> Summary:
    core_files = 0
    core_bytes = 0
    critical_files = 0
    critical_bytes = 0
    deletable_files = 0
    deletable_bytes = 0

    for classification in classifications:
        if classification.tier is Tier.CORE:
            core_files += 1
            core_bytes += classification.size_bytes
        elif classification.tier is Tier.CRITICAL_PROCESS:
            critical_files += 1
            critical_bytes += classification.size_bytes
        else:
            deletable_files += 1
            deletable_bytes += classification.size_bytes

    total_files = core_files + critical_files + deletable_files
    total_bytes = core_bytes + critical_bytes + deletable_bytes
    return Summary(
        total_files=total_files,
        total_bytes=total_bytes,
        core_files=core_files,
        core_bytes=core_bytes,
        critical_files=critical_files,
        critical_bytes=critical_bytes,
        deletable_files=deletable_files,
        deletable_bytes=deletable_bytes,
    )


def _human_size(size_bytes: int) -> str:
    """Format bytes as a human-readable string (e.g. 1.2 GB)."""
    value = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(value) < 1024:
            return f"{value:,.1f} {unit}" if value != int(value) else f"{int(value):,} {unit}"
        value /= 1024
    return f"{value:,.1f} PB"


def render_summary(summary: Summary, *, dry_run: bool) -> str:
    mode = "Dry run" if dry_run else "Apply"
    return "\n".join(
        (
            f"{mode} summary",
            f"Total files: {summary.total_files:,}  ({_human_size(summary.total_bytes)})",
            f"Core files: {summary.core_files:,}  ({_human_size(summary.core_bytes)})",
            f"Critical-process files: {summary.critical_files:,}  ({_human_size(summary.critical_bytes)})",
            f"Deletable files: {summary.deletable_files:,}  ({_human_size(summary.deletable_bytes)})",
            f"Potential savings: {_human_size(summary.deletable_bytes)}",
        )
    )