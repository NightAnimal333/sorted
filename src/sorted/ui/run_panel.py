from __future__ import annotations

from pathlib import Path
from typing import Callable

import flet as ft

from sorted.ui import dialogs
from sorted.ui.directory_picker import DirectoryPickerPanel


class RunPanel:
    """Composes a directory picker with the "sort subdirectories" checkbox, the Run \
    button, and the Undo/View Log actions."""

    def __init__(
        self,
        page: ft.Page,
        on_run: Callable[[Path, bool], None],
        on_undo: Callable[[], None],
        on_view_log: Callable[[], None],
    ) -> None:
        self._page = page
        self._on_run = on_run
        self._has_directory = False
        self._rules_valid = True

        self._directory_picker = DirectoryPickerPanel(
            page, on_directory_selected=self._handle_directory_selected
        )

        self._move_subdirectories_checkbox = ft.Checkbox(
            label="Sort subdirectories", value=False
        )
        self._error_text = ft.Text(
            value="Fix the highlighted rule errors before running.",
            color=ft.Colors.RED,
            visible=False,
        )
        self._run_button = ft.Button(
            content="Run",
            icon=ft.Icons.PLAY_ARROW,
            on_click=self._handle_run_click,
            disabled=True,
        )
        self._undo_button = ft.OutlinedButton(
            content="Undo Last Run",
            icon=ft.Icons.UNDO,
            on_click=lambda e: on_undo(),
            disabled=True,
        )
        self._view_log_button = ft.OutlinedButton(
            content="View Last Run log",
            icon=ft.Icons.HISTORY,
            on_click=lambda e: on_view_log(),
            disabled=True,
        )

        self._view = ft.Column(
            controls=[
                self._directory_picker.control,
                self._move_subdirectories_checkbox,
                self._error_text,
                ft.Row(
                    controls=[self._run_button, self._undo_button, self._view_log_button],
                    spacing=12,
                ),
            ],
            spacing=12,
        )

    @property
    def control(self) -> ft.Control:
        return self._view

    def set_undo_enabled(self, enabled: bool) -> None:
        self._undo_button.disabled = not enabled
        self._undo_button.update()

    def set_view_log_enabled(self, enabled: bool) -> None:
        self._view_log_button.disabled = not enabled
        self._view_log_button.update()

    def set_rules_valid(self, is_valid: bool) -> None:
        self._rules_valid = is_valid
        self._update_run_button_state()

    def _handle_directory_selected(self, directory: Path) -> None:
        self._has_directory = True
        self._update_run_button_state()

    def _update_run_button_state(self) -> None:
        self._run_button.disabled = not (self._has_directory and self._rules_valid)
        self._error_text.visible = not self._rules_valid
        self._run_button.update()
        self._error_text.update()

    def _handle_run_click(self, e: ft.ControlEvent) -> None:
        directory = self._directory_picker.selected_directory
        if directory is None:
            return
        move_subdirectories = bool(self._move_subdirectories_checkbox.value)
        dialogs.show_run_confirmation_dialog(
            self._page,
            directory,
            on_confirm=lambda: self._on_run(directory, move_subdirectories),
        )
