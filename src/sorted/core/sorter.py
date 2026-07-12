from __future__ import annotations

import shutil
from pathlib import Path
from typing import Iterator

from sorted.config.models import SortingConfig
from sorted.core.models import ExcludedEntry, MoveOperation


class FileSorter:
    """Pure business logic — no I/O side effects beyond the filesystem, no UI calls."""

    def __init__(self, config: SortingConfig) -> None:
        self._config = config

    def sort(
        self, directory: Path, move_subdirectories: bool = False
    ) -> Iterator[tuple[int, int, MoveOperation | ExcludedEntry]]:
        """Yields `(completed, total, operation)` once per processed top-level
        entry, `completed`/`total` counting position in the listing (so a
        skipped subdirectory still advances them even though it yields no
        operation). Callers that just want the operations list can do
        `[op for _, _, op in sorter.sort(directory)]`.
        """
        managed_names = self._config.managed_folder_names()
        entries = sorted(directory.iterdir())
        total = len(entries)

        for index, entry in enumerate(entries, start=1):
            rule = self._config.matching_exclude_rule(entry)
            if rule is not None:
                operation: MoveOperation | ExcludedEntry | None = ExcludedEntry(
                    path=entry, rule=rule
                )
            elif entry.is_dir():
                operation = self._handle_subdirectory(entry, managed_names, move_subdirectories)
            else:
                operation = self._handle_file(entry)
            if operation is not None:
                yield index, total, operation

    def _handle_file(self, file_path: Path) -> MoveOperation:
        target_folder = self._config.folder_for(file_path.suffix)
        return self._move(file_path, file_path.parent / target_folder)

    def _handle_subdirectory(
        self, dir_path: Path, managed_names: set[str], move_subdirectories: bool
    ) -> MoveOperation | None:
        if dir_path.name in managed_names or not move_subdirectories:
            return None
        return self._move(dir_path, dir_path.parent / self._config.subdirectory_folder)

    def _move(self, source: Path, destination_dir: Path) -> MoveOperation:
        destination = destination_dir / source.name
        if destination.exists():
            return MoveOperation(
                source=source,
                destination=destination,
                success=False,
                error=f"'{destination.name}' already exists in '{destination_dir.name}'",
            )

        destination_dir.mkdir(parents=True, exist_ok=True)
        try:
            shutil.move(str(source), str(destination))
            return MoveOperation(source=source, destination=destination, success=True)
        except OSError as exc:
            return MoveOperation(source=source, destination=destination, success=False, error=str(exc))
