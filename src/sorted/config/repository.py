from __future__ import annotations

import json
from pathlib import Path

from platformdirs import user_config_dir

from sorted import constants
from sorted.config.models import SortingConfig
from sorted.config.profiles import ProfileHistory


class ConfigRepository:
    """Loads/saves a SortingConfig as JSON at a caller-supplied path, and
    resolves which profile a fresh app launch should start from.
    """

    def __init__(self, config_dir: Path | None = None) -> None:
        self._config_dir = config_dir or Path(user_config_dir(constants.APP_NAME))

    def load(self, path: Path) -> SortingConfig:
        data = json.loads(path.read_text(encoding="utf-8"))
        return SortingConfig.from_dict(data)

    def save(self, config: SortingConfig, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(config.to_dict(), indent=2), encoding="utf-8")

    def default_config(self) -> SortingConfig:
        return SortingConfig.default()

    def default_profile_path(self) -> Path:
        return self._config_dir / constants.DEFAULT_PROFILE_FILENAME

    def resolve_startup_config(
        self, profile_history: ProfileHistory
    ) -> tuple[SortingConfig, Path]:
        last_used = profile_history.last_used()
        if last_used is not None and last_used.exists():
            return self.load(last_used), last_used

        default_path = self.default_profile_path()
        default_config = self.default_config()
        self.save(default_config, default_path)
        profile_history.add(default_path)
        return default_config, default_path
