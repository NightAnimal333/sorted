from __future__ import annotations

import json
from pathlib import Path

from platformdirs import user_config_dir

from sorted import constants


class ProfileHistory:
    """Remembers which profile JSON files were used recently, so the UI can
    offer a dropdown of recent profiles in addition to browsing for a file.
    """

    def __init__(self, index_path: Path | None = None) -> None:
        self._index_path = index_path or (
            Path(user_config_dir(constants.APP_NAME)) / constants.RECENTS_FILENAME
        )

    def recent_paths(self) -> list[Path]:
        if not self._index_path.exists():
            return []
        data = json.loads(self._index_path.read_text(encoding="utf-8"))
        return [Path(entry) for entry in data.get("recent", [])]

    def last_used(self) -> Path | None:
        paths = self.recent_paths()
        return paths[0] if paths else None

    def add(self, path: Path) -> None:
        remaining = [p for p in self.recent_paths() if p != path]
        updated = [path, *remaining]
        self._write(updated)

    def prune_missing(self) -> list[Path]:
        """Drop recent paths that no longer exist on disk. Returns the ones removed."""
        paths = self.recent_paths()
        missing = [p for p in paths if not p.exists()]
        if missing:
            self._write([p for p in paths if p.exists()])
        return missing

    def _write(self, paths: list[Path]) -> None:
        self._index_path.parent.mkdir(parents=True, exist_ok=True)
        self._index_path.write_text(
            json.dumps({"recent": [str(p) for p in paths]}, indent=2),
            encoding="utf-8",
        )
