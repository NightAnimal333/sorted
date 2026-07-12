from __future__ import annotations

from pathlib import Path
from typing import Callable, Optional

import flet as ft

from sorted.config.models import SortingConfig
from sorted.config.profiles import ProfileHistory
from sorted.config.repository import ConfigRepository
from sorted.ui import dialogs


class ProfileBar:
    """Dropdown of recently used profiles, plus Browse/Save/Save As."""

    _BROWSE_KEY = "__browse__"

    def __init__(
        self,
        page: ft.Page,
        repository: ConfigRepository,
        profile_history: ProfileHistory,
        on_profile_loaded: Callable[[SortingConfig, Path], None],
    ) -> None:
        self._page = page
        self._repository = repository
        self._profile_history = profile_history
        self._on_profile_loaded = on_profile_loaded
        self._current_path: Optional[Path] = None
        self._get_current_config: Optional[Callable[[], SortingConfig]] = None

        self._open_picker = ft.FilePicker()
        self._save_picker = ft.FilePicker()

        self._dropdown = ft.Dropdown(
            width=320, options=[], on_select=self._handle_dropdown_select
        )
        self._save_button = ft.Button(
            content="Save", icon=ft.Icons.SAVE, on_click=self._handle_save
        )
        self._save_as_button = ft.OutlinedButton(
            content="Save As…", icon=ft.Icons.SAVE_AS, on_click=self._handle_save_as
        )

        self._view = ft.Row(
            controls=[self._dropdown, self._save_button, self._save_as_button], spacing=12
        )

    @property
    def control(self) -> ft.Control:
        return self._view

    def bind_config_provider(self, provider: Callable[[], SortingConfig]) -> None:
        self._get_current_config = provider

    def set_active_profile(self, path: Path) -> None:
        self._current_path = path
        self._refresh_options()

    def _refresh_options(self) -> None:
        recent = self._profile_history.recent_paths()
        options = [ft.DropdownOption(key=str(p), text=p.name) for p in recent]
        options.append(ft.DropdownOption(key=self._BROWSE_KEY, text="Browse…"))
        self._dropdown.options = options
        self._dropdown.value = str(self._current_path) if self._current_path else None
        self._dropdown.update()

    async def _handle_dropdown_select(self, e: ft.ControlEvent) -> None:
        if self._dropdown.value == self._BROWSE_KEY:
            files = await self._open_picker.pick_files(
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["json"],
                allow_multiple=False,
            )
            if not files or not files[0].path:
                self._dropdown.value = str(self._current_path) if self._current_path else None
                self._dropdown.update()
                return
            self._load(Path(files[0].path))
            return

        if self._dropdown.value:
            self._load(Path(self._dropdown.value))

    def _load(self, path: Path) -> None:
        if not path.exists():
            missing = self._profile_history.prune_missing()
            dialogs.show_missing_profiles_dialog(self._page, missing)
            self._refresh_options()
            return

        config = self._repository.load(path)
        self._profile_history.add(path)
        self._current_path = path
        self._on_profile_loaded(config, path)
        self._refresh_options()

    def _handle_save(self, e: ft.ControlEvent) -> None:
        if self._current_path is None or self._get_current_config is None:
            return
        self._repository.save(self._get_current_config(), self._current_path)
        dialogs.show_profile_saved_dialog(self._page, self._current_path.name)

    async def _handle_save_as(self, e: ft.ControlEvent) -> None:
        if self._get_current_config is None:
            return
        result = await self._save_picker.save_file(
            file_name="profile.json",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"],
        )
        if not result:
            return
        path = Path(result)
        if path.suffix.lower() != ".json":
            path = path.with_suffix(".json")
        self._repository.save(self._get_current_config(), path)
        self._profile_history.add(path)
        self._current_path = path
        self._refresh_options()
        dialogs.show_profile_saved_dialog(self._page, path.name)
