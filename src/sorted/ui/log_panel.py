from __future__ import annotations

from sorted.core.models import ExcludedEntry, MoveOperation


class LogPanel:
    """Tracks the results of the most recent run/undo for later viewing in a dialog."""

    def __init__(self) -> None:
        self._operations: list[MoveOperation | ExcludedEntry] = []

    def show_operations(self, operations: list[MoveOperation | ExcludedEntry]) -> None:
        self._operations = operations

    @property
    def operations(self) -> list[MoveOperation | ExcludedEntry]:
        return self._operations
