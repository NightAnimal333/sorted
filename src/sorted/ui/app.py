from __future__ import annotations

from pathlib import Path

import flet as ft

from sorted.config.models import SortingConfig
from sorted.config.profiles import ProfileHistory
from sorted.config.repository import ConfigRepository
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
                    self._profile_bar.control,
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

    def _on_profile_loaded(self, config: SortingConfig, path: Path) -> None:
        self._rules_editor.load_config(config)

    def _on_rules_validity_changed(self, is_valid: bool) -> None:
        self._run_panel.set_rules_valid(is_valid)

    def _on_run_clicked(self, directory: Path, move_subdirectories: bool) -> None:
        config = self._rules_editor.current_config()
        operations = FileSorter(config).sort(directory, move_subdirectories=move_subdirectories)
        self._undo_manager.record(operations)
        self._log_panel.show_operations(operations)
        self._run_panel.set_undo_enabled(self._undo_manager.can_undo())
        self._run_panel.set_view_log_enabled(bool(self._log_panel.operations))
        dialogs.show_run_summary_dialog(self._page, operations)

    def _on_undo_clicked(self) -> None:
        results = self._undo_manager.undo()
        self._log_panel.show_operations(results)
        self._run_panel.set_undo_enabled(self._undo_manager.can_undo())
        self._run_panel.set_view_log_enabled(bool(self._log_panel.operations))
        failures = [op for op in results if not op.success]
        if failures:
            dialogs.show_conflict_dialog(self._page, failures)

    def _on_view_log_clicked(self) -> None:
        dialogs.show_log_dialog(self._page, self._log_panel.operations)
