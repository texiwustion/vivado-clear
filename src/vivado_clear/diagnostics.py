"""Diagnostic report for understanding classification coverage gaps."""

from collections import Counter
from pathlib import Path

from .classifier import DEFAULT_REASON, _find_generated_directory
from .models import FileClassification, Tier
from .reporter import _human_size
from .rules import SKIP_DIRS


def render_diagnostics(
    classifications: list[FileClassification],
    project_dir: Path,
    *,
    top_n: int = 25,
) -> str:
    """Build a diagnostic report showing where unmatched files live."""
    lines: list[str] = []

    # ── Skipped installation / tool directories ─────────────────────
    skipped = sorted(
        d.name for d in project_dir.iterdir()
        if d.is_dir() and d.name in SKIP_DIRS
    )
    if skipped:
        lines.append(f"═══ Skipped {len(skipped)} Tool/Installation Directories ═══")
        for name in skipped:
            lines.append(f"  {name}/")
        lines.append("")

    # ── Overall breakdown ───────────────────────────────────────────
    by_tier: dict[Tier, list[FileClassification]] = {t: [] for t in Tier}
    for c in classifications:
        by_tier[c.tier].append(c)

    lines.append("═══ Classification Breakdown ═══")
    for tier in Tier:
        files = by_tier[tier]
        total = sum(f.size_bytes for f in files)
        lines.append(f"  {tier.value:20s}  {len(files):>8,} files  {_human_size(total):>10s}")
    lines.append("")

    # ── Unmatched files (reason == DEFAULT_REASON) ──────────────────
    unmatched = [c for c in classifications if c.reason == DEFAULT_REASON]
    lines.append(f"═══ Unmatched Files (kept by safe default): {len(unmatched):,} ═══")
    if not unmatched:
        lines.append("  (none — all files matched a rule!)")
        return "\n".join(lines)

    unmatched_bytes = sum(c.size_bytes for c in unmatched)
    lines.append(f"  Total unmatched size: {_human_size(unmatched_bytes)}")
    lines.append("")

    # ── Top extensions among unmatched ──────────────────────────────
    ext_count: Counter[str] = Counter()
    ext_bytes: Counter[str] = Counter()
    for c in unmatched:
        ext = c.path.suffix.lower() or "(no ext)"
        ext_count[ext] += 1
        ext_bytes[ext] += c.size_bytes

    lines.append(f"── Top {top_n} Unmatched Extensions (by file count) ──")
    for ext, count in ext_count.most_common(top_n):
        size = _human_size(ext_bytes[ext])
        lines.append(f"  {ext:20s}  {count:>8,} files  {size:>10s}")
    lines.append("")

    lines.append(f"── Top {top_n} Unmatched Extensions (by size) ──")
    for ext, size_bytes in ext_bytes.most_common(top_n):
        count = ext_count[ext]
        lines.append(f"  {ext:20s}  {count:>8,} files  {_human_size(size_bytes):>10s}")
    lines.append("")

    # ── Top parent directories among unmatched ──────────────────────
    dir_count: Counter[str] = Counter()
    dir_bytes: Counter[str] = Counter()
    for c in unmatched:
        # Use 2-level relative parent for grouping
        try:
            rel = c.path.relative_to(project_dir)
        except ValueError:
            rel = c.path
        parts = rel.parts[:-1]  # exclude filename
        if len(parts) >= 2:
            key = str(Path(parts[0]) / parts[1])
        elif len(parts) == 1:
            key = parts[0]
        else:
            key = "."
        dir_count[key] += 1
        dir_bytes[key] += c.size_bytes

    lines.append(f"── Top {top_n} Unmatched Directories (by file count) ──")
    for d, count in dir_count.most_common(top_n):
        size = _human_size(dir_bytes[d])
        lines.append(f"  {d:50s}  {count:>8,} files  {size:>10s}")
    lines.append("")

    lines.append(f"── Top {top_n} Unmatched Directories (by size) ──")
    for d, size_bytes in dir_bytes.most_common(top_n):
        count = dir_count[d]
        lines.append(f"  {d:50s}  {count:>8,} files  {_human_size(size_bytes):>10s}")
    lines.append("")

    # ── Check: are there dirs that LOOK generated but aren't matched? ─
    suspect_dirs: Counter[str] = Counter()
    suspect_bytes: Counter[str] = Counter()
    suspect_keywords = (
        "synth_", "impl_", "sim_", "_xsim", "_sim", "managed_ip",
        "ip_repo", ".sdk", ".hdf", "hw_platform",
        "xsim.dir", "work", "xsim", "compile_simlib",
        "ipstatic", "bd", "hdl_netlist",
    )
    for c in unmatched:
        try:
            rel = c.path.relative_to(project_dir)
        except ValueError:
            rel = c.path
        path_str = str(rel).lower()
        for kw in suspect_keywords:
            if kw in path_str:
                suspect_dirs[kw] += 1
                suspect_bytes[kw] += c.size_bytes

    if suspect_dirs:
        lines.append("── Suspect Keywords in Unmatched Paths ──")
        lines.append("  (These paths look auto-generated but weren't caught)")
        for kw, count in suspect_dirs.most_common(20):
            size = _human_size(suspect_bytes[kw])
            lines.append(f"  '{kw}':  {count:>8,} files  {size:>10s}")
        lines.append("")

    # ── Sample unmatched paths ──────────────────────────────────────
    lines.append("── Sample Unmatched Paths (first 30) ──")
    for c in unmatched[:30]:
        try:
            rel = c.path.relative_to(project_dir)
        except ValueError:
            rel = c.path
        lines.append(f"  [{_human_size(c.size_bytes):>8s}] {rel}")

    return "\n".join(lines)
