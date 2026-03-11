# vivado-clear

SCA-aware cleanup tool for Xilinx Vivado project directories.

## What it does

- Scans a Vivado project tree and classifies files as `core`, `critical-process`, or `deletable`
- Preserves SCA-relevant artifacts such as `.bit`, `*_routed.dcp`, `.mmi`, and reports
- Defaults to dry-run so nothing is removed unless deletion is explicitly confirmed

## Usage

Dry run:

```bash
uv run vivado-clear /path/to/project
```

Apply deletions:

```bash
uv run vivado-clear /path/to/project --apply --yes
```

Or use diagnose mode to detect detail info:

```bash
uv run vivado-clear /path/to/project --diagnose
```

## Build and distribute

Build release artifacts locally:

```bash
uv build
```

This generates:

- `dist/vivado_clear-<version>-py3-none-any.whl`
- `dist/vivado_clear-<version>.tar.gz`

Recommended distribution flow for Windows:

1. Build the wheel on this machine with `uv build`
2. Copy the `.whl` file in `dist/` to the target Windows machine
3. Install Python 3.10+ on Windows
4. Install the wheel:

```powershell
py -3.10 -m pip install --user .\vivado_clear-<version>-py3-none-any.whl
```

If the `vivado-clear` command is on `PATH`, use:

```powershell
vivado-clear D:\path\to\vivado-project
vivado-clear D:\path\to\vivado-project --apply --yes
```

If the command is not on `PATH`, use the module form instead:

```powershell
py -3.10 -m vivado_clear.cli D:\path\to\vivado-project
py -3.10 -m vivado_clear.cli D:\path\to\vivado-project --apply --yes
```

Recommended first run:

- Run once without `--apply` to inspect the dry-run result
- Only run with `--apply --yes` after confirming the classification output

## Development

```bash
uv run pytest --cov=src --cov-report=term-missing
uv run ruff check src tests
uv run mypy src
```
