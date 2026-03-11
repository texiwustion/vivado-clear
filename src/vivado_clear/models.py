from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class Tier(Enum):
    CORE = "core"
    CRITICAL_PROCESS = "critical-process"
    DELETABLE = "deletable"


@dataclass(frozen=True)
class Rule:
    pattern: str
    tier: Tier
    reason: str


@dataclass(frozen=True)
class FileClassification:
    path: Path
    tier: Tier
    reason: str
    size_bytes: int


@dataclass(frozen=True)
class Summary:
    total_files: int
    total_bytes: int
    core_files: int
    core_bytes: int
    critical_files: int
    critical_bytes: int
    deletable_files: int
    deletable_bytes: int


@dataclass(frozen=True)
class CleanResult:
    summary: Summary
    deleted_files: int
    deleted_bytes: int
    failed_files: int = 0
