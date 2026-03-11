from .models import Rule, Tier

# ── Directories to skip entirely during scanning ───────────────────
#
# These are Xilinx/AMD tool installations, caches, or VCS metadata.
# They never contain user project files and can be enormous (50K+ files).

SKIP_DIRS: frozenset[str] = frozenset({
    # Xilinx / AMD tool installations
    "Vitis_HLS",
    "Vitis",
    "Vivado",
    "SDK",
    "Model_Composer",
    "DocNav",
    "xic",
    ".xinstall",
    "ids_lite",
    "cables",
    "Petalinux",
    # Version control
    ".git",
    ".svn",
    ".hg",
})

# ── Generated (regenerable) directories ─────────────────────────────
#
# Files inside these directories are regenerable by Vivado.
# The classifier inverts rule priority here: everything is DELETABLE
# *unless* it matches a PRECIOUS pattern (final outputs worth keeping).

# Suffix-based: match directories like project.runs, project.cache, …
GENERATED_DIR_SUFFIXES: tuple[str, ...] = (
    ".runs",
    ".cache",
    ".gen",
    ".sim",
    ".ip_user_files",
    ".hw",
    ".hbs",
)

# Exact-name: directories with these specific names
GENERATED_DIR_NAMES: frozenset[str] = frozenset({
    ".Xil",
    ".cache",
    "ip_cache",
    "NA",
    "hd_visual",
    "webtalk",
    "xsim.dir",
    "compile_simlib",
    "__pycache__",
})

# ── Precious patterns: outputs to preserve inside generated dirs ────
PRECIOUS_PATTERNS: tuple[Rule, ...] = (
    Rule("**/*_routed.dcp", Tier.CRITICAL_PROCESS, "Routed checkpoint"),
    Rule("**/*.bit", Tier.CRITICAL_PROCESS, "Bitstream"),
    Rule("**/*.bin", Tier.CRITICAL_PROCESS, "Binary bitstream"),
    Rule("**/*.mmi", Tier.CRITICAL_PROCESS, "Memory map info"),
    Rule("**/*.ltx", Tier.CRITICAL_PROCESS, "Debug probe file"),
    Rule("**/*.rpt", Tier.CRITICAL_PROCESS, "Implementation report"),
)

# ── Source / config files: always keep (outside generated dirs) ─────
KEEP_RULES: tuple[Rule, ...] = (
    Rule("**/*.v", Tier.CORE, "Verilog source"),
    Rule("**/*.sv", Tier.CORE, "SystemVerilog source"),
    Rule("**/*.svh", Tier.CORE, "SystemVerilog header"),
    Rule("**/*.vhd", Tier.CORE, "VHDL source"),
    Rule("**/*.vhdl", Tier.CORE, "VHDL source"),
    Rule("**/*.xdc", Tier.CORE, "Constraints file"),
    Rule("**/*.tcl", Tier.CORE, "Tcl script"),
    Rule("**/*.bd", Tier.CORE, "Block design"),
    Rule("**/*.xci", Tier.CORE, "IP customization"),
    Rule("**/*.xpr", Tier.CORE, "Vivado project file"),
    Rule("**/*.py", Tier.CORE, "Python source"),
    Rule("**/*.npy", Tier.CORE, "Trace dataset"),
    Rule("**/*.npz", Tier.CORE, "Trace dataset"),
    Rule("**/*.mk", Tier.CORE, "Build configuration"),
    Rule("**/*.wcfg", Tier.CORE, "Waveform configuration"),
    Rule("**/*.mem", Tier.CORE, "Memory initialization"),
    Rule("**/*.coe", Tier.CORE, "Memory initialization"),
    Rule("**/Makefile", Tier.CORE, "Build configuration"),
    Rule("**/*.bit", Tier.CRITICAL_PROCESS, "Bitstream"),
    Rule("**/*.bin", Tier.CRITICAL_PROCESS, "Binary bitstream"),
    Rule("**/*_routed.dcp", Tier.CRITICAL_PROCESS, "Routed checkpoint"),
    Rule("**/*.mmi", Tier.CRITICAL_PROCESS, "Memory map info"),
    Rule("**/*.ltx", Tier.CRITICAL_PROCESS, "Debug probe file"),
    Rule("**/*.rpt", Tier.CRITICAL_PROCESS, "Implementation report"),
)

# ── Delete rules: file patterns deletable even outside generated dirs ─
DELETE_RULES: tuple[Rule, ...] = (
    # Waveform / simulation artifacts
    Rule("**/*.wdb", Tier.DELETABLE, "Simulation waveform database"),
    Rule("**/*.vcd", Tier.DELETABLE, "Value Change Dump"),
    Rule("**/*.wdf", Tier.DELETABLE, "Waveform data file"),
    # Vivado metadata / protobuf / telemetry
    Rule("**/*.pb", Tier.DELETABLE, "Vivado protobuf file"),
    Rule("**/*.str", Tier.DELETABLE, "Vivado string file"),
    Rule("**/*.xpe", Tier.DELETABLE, "Xilinx Power Estimator file"),
    # Journals and logs (including numbered variants: vivado_12345.jou)
    Rule("**/vivado.jou", Tier.DELETABLE, "Vivado journal"),
    Rule("**/vivado.log", Tier.DELETABLE, "Vivado log"),
    Rule("**/vivado_*.jou", Tier.DELETABLE, "Vivado journal"),
    Rule("**/vivado_*.log", Tier.DELETABLE, "Vivado log"),
    # Misc
    Rule("**/*.backup", Tier.DELETABLE, "Backup file"),
    Rule("**/usage_statistics*", Tier.DELETABLE, "Vivado telemetry"),
)
