import argparse
import sys
from pathlib import Path
from typing import Sequence

from .cleaner import clean_project
from .diagnostics import render_diagnostics
from .reporter import render_summary
from .scanner import scan_project


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vivado-clear")
    parser.add_argument("project_dir", help="Path to the Vivado project directory")
    parser.add_argument("--apply", action="store_true", help="Delete deletable files")
    parser.add_argument("--yes", action="store_true", help="Confirm deletion when using --apply")
    parser.add_argument(
        "--diagnose",
        action="store_true",
        help="Show diagnostic report of unmatched (kept-by-default) files",
    )
    args = parser.parse_args(argv)

    project_dir = Path(args.project_dir)

    # ── Diagnose mode: scan + report, no deletion ──────────────────
    if args.diagnose:
        try:
            classifications = scan_project(project_dir)
        except (FileNotFoundError, NotADirectoryError) as error:
            print(str(error), file=sys.stderr)
            return 1
        print(render_diagnostics(classifications, project_dir))
        return 0

    if args.apply and not args.yes:
        print("--apply requires --yes confirmation.", file=sys.stderr)
        return 2

    dry_run = not args.apply
    try:
        result = clean_project(project_dir, dry_run=dry_run, confirmed=args.yes)
    except (FileNotFoundError, NotADirectoryError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1

    print(render_summary(result.summary, dry_run=dry_run))
    if result.failed_files > 0:
        print(f"Skipped {result.failed_files} file(s) due to filesystem errors.", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
