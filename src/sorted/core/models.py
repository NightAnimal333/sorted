from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class MoveOperation:
    source: Path
    destination: Path
    success: bool
    error: str | None = None
