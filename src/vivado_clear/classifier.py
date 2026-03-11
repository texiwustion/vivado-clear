from fnmatch import fnmatch
from pathlib import Path

from .models import FileClassification, Rule, Tier
from .rules import (
    DELETE_RULES,
    GENERATED_DIR_NAMES,
    GENERATED_DIR_SUFFIXES,
    KEEP_RULES,
    PRECIOUS_PATTERNS,
)

DEFAULT_REASON = "Unmatched path kept for safety"


def classify_path(path: Path, *, size_bytes: int) -> FileClassification:
    normalized_path = path.as_posix()

    # 1) Inside a generated (regenerable) directory?
    #    Priority is INVERTED: everything deletable except precious outputs.
    gen_dir = _find_generated_directory(path)
    if gen_dir is not None:
        for rule in PRECIOUS_PATTERNS:
            if fnmatch(normalized_path, rule.pattern):
                return FileClassification(
                    path=path,
                    tier=rule.tier,
                    reason=rule.reason,
                    size_bytes=size_bytes,
                )
        return FileClassification(
            path=path,
            tier=Tier.DELETABLE,
            reason=f"Generated file in {gen_dir}/",
            size_bytes=size_bytes,
        )

    # 2) Outside generated dirs: keep rules → delete rules → safe default
    rule = _find_rule(normalized_path)
    if rule is None:
        return FileClassification(
            path=path,
            tier=Tier.CORE,
            reason=DEFAULT_REASON,
            size_bytes=size_bytes,
        )

    return FileClassification(
        path=path,
        tier=rule.tier,
        reason=rule.reason,
        size_bytes=size_bytes,
    )


def _find_generated_directory(path: Path) -> str | None:
    """Return the generated-directory component name, or *None*."""
    for part in path.parts[:-1]:  # skip the filename itself
        if part in GENERATED_DIR_NAMES:
            return part
        for suffix in GENERATED_DIR_SUFFIXES:
            if part.endswith(suffix) and len(part) > len(suffix):
                return part
    return None


def _find_rule(normalized_path: str) -> Rule | None:
    for rule in KEEP_RULES:
        if fnmatch(normalized_path, rule.pattern):
            return rule

    for rule in DELETE_RULES:
        if fnmatch(normalized_path, rule.pattern):
            return rule

    return None
