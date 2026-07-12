from __future__ import annotations

import asyncio
from pathlib import Path

import flet as ft

from sorted import constants
from sorted.config.models import SortingConfig
from sorted.config.profiles import ProfileHistory
from sorted.config.repository import ConfigRepository
from sorted.core.models import ExcludedEntry, MoveOperation
from sorted.core.sorter import FileSorter
from sorted.core.undo import UndoManager
from sorted.ui import dialogs
from sorted.ui.log_panel import LogPanel
from sorted.ui.profile_bar import ProfileBar
from sorted.ui.rules_editor import RulesEditorPanel
from sorted.ui.run_panel import RunPanel


class SortedApp:
    """Top-level controller: owns the Flet Page, wires panels together."""

    def __init__(
        self,
        page: ft.Page,
        repository: ConfigRepository,
        profile_history: ProfileHistory,
        undo_manager: UndoManager,
    ) -> None:
        self._page = page
        self._repository = repository
        self._profile_history = profile_history
        self._undo_manager = undo_manager

        missing_profiles = profile_history.prune_missing()
        config, path = repository.resolve_startup_config(profile_history)

        self._rules_editor = RulesEditorPanel(
            page, on_validity_changed=self._on_rules_validity_changed
        )
        self._run_panel = RunPanel(
            page,
            on_run=self._on_run_clicked,
            on_undo=self._on_undo_clicked,
            on_view_log=self._on_view_log_clicked,
        )
        self._log_panel = LogPanel()
        self._profile_bar = ProfileBar(
            page, repository, profile_history, on_profile_loaded=self._on_profile_loaded
        )
        self._profile_bar.bind_config_provider(self._rules_editor.current_config)

        # The window itself needs to own the scroll — a Column scrolls only
        # when it has a bounded height to overflow against, which it doesn't
        # get by just sitting directly under the page. ALWAYS keeps the
        # scrollbar visible even when not actively scrolling.
        page.scroll = ft.ScrollMode.ALWAYS

        # Controls must be attached to the page before any panel calls
        # `.update()` on itself during initialization below.
        page.add(
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            self._profile_bar.control,
                            ft.Container(
                                content=ft.Text(
                                    f"v{constants.APP_VERSION}",
                                    size=12,
                                    color=ft.Colors.GREY_400,
                                ),
                                padding=ft.Padding.only(right=16),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Divider(),
                    self._run_panel.control,
                    ft.Divider(),
                    self._rules_editor.control,
                ],
                spacing=16,
            )
        )

        self._rules_editor.load_config(config)
        self._profile_bar.set_active_profile(path)
        self._run_panel.set_undo_enabled(self._undo_manager.can_undo())

        if missing_profiles:
            dialogs.show_missing_profiles_dialog(page, missing_profiles)

    def _on_profile_loaded(self, config: SortingConfig, path: Path) -> None:
        self._rules_editor.load_config(config)

    def _on_rules_validity_changed(self, is_valid: bool) -> None:
        self._run_panel.set_rules_valid(is_valid)

    async def _on_run_clicked(self, directory: Path, move_subdirectories: bool) -> None:
        config = self._rules_editor.current_config()
        self._run_panel.start_progress()

        operations: list[MoveOperation | ExcludedEntry] = []
        for completed, total, operation in FileSorter(config).sort(
            directory, move_subdirectories=move_subdirectories
        ):
            operations.append(operation)
            self._run_panel.update_progress(completed, total)
            await asyncio.sleep(0)

        self._run_panel.finish_progress()
        self._undo_manager.record(operations)
        self._log_panel.show_operations(operations)
        self._run_panel.set_undo_enabled(self._undo_manager.can_undo())
        self._run_panel.set_view_log_enabled(bool(self._log_panel.operations))
        dialogs.show_run_summary_dialog(self._page, operations)

    async def _on_undo_clicked(self) -> None:
        self._run_panel.start_progress()

        results: list[MoveOperation] = []
        for completed, total, operation in self._undo_manager.undo():
            results.append(operation)
            self._run_panel.update_progress(completed, total)
            await asyncio.sleep(0)

        self._run_panel.finish_progress()
        self._log_panel.show_operations(results)
        self._run_panel.set_undo_enabled(self._undo_manager.can_undo())
        self._run_panel.set_view_log_enabled(bool(self._log_panel.operations))
        failures = [op for op in results if not op.success]
        if failures:
            dialogs.show_conflict_dialog(self._page, failures)

    def _on_view_log_clicked(self) -> None:
        dialogs.show_log_dialog(self._page, self._log_panel.operations)
