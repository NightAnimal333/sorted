from __future__ import annotations

import shutil

from sorted.core.models import MoveOperation


class UndoManager:
    """Tracks the most recent FileSorter run (in-memory, current session only)
    and can reverse it by moving each successful operation's destination back
    to its original source, in reverse order.
    """

    def __init__(self) -> None:
        self._last_operations: list[MoveOperation] = []

    def record(self, operations: list[MoveOperation]) -> None:
        self._last_operations = [op for op in operations if op.success]

    def can_undo(self) -> bool:
        return bool(self._last_operations)

    def undo(self) -> list[MoveOperation]:
        results = [self._reverse(op) for op in reversed(self._last_operations)]
        self._last_operations = []
        return results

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
