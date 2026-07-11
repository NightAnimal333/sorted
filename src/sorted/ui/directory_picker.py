from __future__ import annotations

from pathlib import Path
from typing import Callable, Optional

import flet as ft


class DirectoryPickerPanel:
    """Reusable native directory picker widget."""

    def __init__(self, page: ft.Page, on_directory_selected: Callable[[Path], None]) -> None:
        self._page = page
        self._on_directory_selected = on_directory_selected
        self._selected_directory: Optional[Path] = None

        self._file_picker = ft.FilePicker()

        self._path_text = ft.Text(value="No directory selected", italic=True)
        self._button = ft.Button(
            content="Choose Directory",
            icon=ft.Icons.FOLDER_OPEN,
            on_click=self._handle_click,
        )

        self._view = ft.Row(controls=[self._button, self._path_text], spacing=12)

    @property
    def control(self) -> ft.Control:
        return self._view

    @property
    def selected_directory(self) -> Optional[Path]:
        return self._selected_directory

    async def _handle_click(self, e: ft.ControlEvent) -> None:
        result = await self._file_picker.get_directory_path()
        if not result:
            return
        self._selected_directory = Path(result)
        self._path_text.value = str(self._selected_directory)
        self._path_text.italic = False
        self._path_text.update()
        self._on_directory_selected(self._selected_directory)
