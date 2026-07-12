from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sorted.config.models import ExcludeRule


@dataclass
class MoveOperation:
    source: Path
    destination: Path
    success: bool
    error: str | None = None


@dataclass
class ExcludedEntry:
    path: Path
    rule: ExcludeRule
