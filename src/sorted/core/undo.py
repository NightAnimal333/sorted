from __future__ import annotations

import shutil
from typing import Iterator

from sorted.core.models import ExcludedEntry, MoveOperation


class UndoManager:
    """Tracks the most recent FileSorter run (in-memory, current session only)
    and can reverse it by moving each successful operation's destination back
    to its original source, in reverse order.
    """

    def __init__(self) -> None:
        self._last_operations: list[MoveOperation] = []

    def record(self, operations: list[MoveOperation | ExcludedEntry]) -> None:
        self._last_operations = [
            op for op in operations if isinstance(op, MoveOperation) and op.success
        ]

    def can_undo(self) -> bool:
        return bool(self._last_operations)

    def undo(self) -> Iterator[tuple[int, int, MoveOperation]]:
        """Yields `(completed, total, operation)` once per reversed operation —
        same shape as `FileSorter.sort()` so the UI can report progress
        identically for both flows. Must be fully consumed (e.g. via a `for`
        loop or `list(...)`): the generator only clears the recorded run once
        exhausted, so a caller that drops it half-iterated leaves `can_undo()`
        still `True`.
        """
        operations = list(reversed(self._last_operations))
        total = len(operations)
        try:
            for index, operation in enumerate(operations, start=1):
                yield index, total, self._reverse(operation)
        finally:
            self._last_operations = []

    def _reverse(self, operation: MoveOperation) -> MoveOperation:
        source, destination = operation.destination, operation.source
        if destination.exists():
            return MoveOperation(
                source=source,
                destination=destination,
                success=False,
                error=f"'{destination.name}' already exists at the original location",
            )

        try:
            shutil.move(str(source), str(destination))
            return MoveOperation(source=source, destination=destination, success=True)
        except OSError as exc:
            return MoveOperation(source=source, destination=destination, success=False, error=str(exc))
