from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import flet as ft

from sorted import constants
from sorted.config.models import SortingConfig, SortingRule


@dataclass
class _RuleRow:
    container: ft.Container
    extension_field: ft.TextField
    target_field: ft.TextField
    error_text: ft.Text


class RulesEditorPanel:
    """Editable extension→folder rules list plus the fallback/subdirectory folder fields."""

    def __init__(
        self, page: ft.Page, on_validity_changed: Callable[[bool], None]
    ) -> None:
        self._page = page
        self._on_validity_changed = on_validity_changed
        self._rows: list[_RuleRow] = []

        self._fallback_field = ft.TextField(
            label="Fallback folder",
            value=constants.DEFAULT_FALLBACK_FOLDER,
            width=220,
            on_blur=self._handle_field_change,
        )
        self._fallback_error = ft.Text(
            value="", color=ft.Colors.RED, size=12, visible=False
        )
        self._subdirectory_field = ft.TextField(
            label="Subdirectory folder",
            value=constants.DEFAULT_SUBDIRECTORY_FOLDER,
            width=220,
            on_blur=self._handle_field_change,
        )
        self._subdirectory_error = ft.Text(
            value="", color=ft.Colors.RED, size=12, visible=False
        )
        self._rows_column = ft.Column(controls=[], spacing=4)
        self._add_button = ft.TextButton(
            content="Add Rule", icon=ft.Icons.ADD, on_click=self._handle_add_rule
        )
        self._sort_button = ft.TextButton(
            content="Sort by Target Folder",
            icon=ft.Icons.SORT,
            on_click=self._handle_sort_by_target_folder,
        )

        self._view = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Column(
                            controls=[self._fallback_field, self._fallback_error],
                            spacing=2,
                        ),
                        ft.Column(
                            controls=[self._subdirectory_field, self._subdirectory_error],
                            spacing=2,
                        ),
                    ],
                    spacing=12,
                ),
                ft.Row(controls=[self._add_button, self._sort_button], spacing=12),
                self._rows_column,
            ],
            spacing=12,
        )

    @property
    def control(self) -> ft.Control:
        return self._view

    def load_config(self, config: SortingConfig) -> None:
        self._fallback_field.value = config.fallback_folder
        self._subdirectory_field.value = config.subdirectory_folder
        self._rows = [
            self._build_row(rule.extension, rule.target_folder) for rule in config.rules
        ]
        self._rows_column.controls = [row.container for row in self._rows]
        # Mounts the freshly built row controls onto the page — required
        # before _validate() can call .update() on any of them individually.
        self._rows_column.update()
        self._validate()
        self._page.update()

    def current_config(self) -> SortingConfig:
        rules: list[SortingRule] = []
        for row in self._rows:
            if row.extension_field.value and row.target_field.value:
                rules.append(
                    SortingRule(
                        extension=row.extension_field.value,
                        target_folder=row.target_field.value,
                    )
                )
        return SortingConfig(
            rules=rules,
            fallback_folder=self._fallback_field.value or constants.DEFAULT_FALLBACK_FOLDER,
            subdirectory_folder=self._subdirectory_field.value
            or constants.DEFAULT_SUBDIRECTORY_FOLDER,
        )

    def _build_row(self, extension: str, target_folder: str) -> _RuleRow:
        extension_field = ft.TextField(
            label="Extension", value=extension, expand=1, on_blur=self._handle_field_change
        )
        target_field = ft.TextField(
            label="Target Folder",
            value=target_folder,
            expand=1,
            on_blur=self._handle_field_change,
        )
        delete_button = ft.IconButton(icon=ft.Icons.DELETE_OUTLINE)
        error_text = ft.Text(value="", color=ft.Colors.RED, size=12, visible=False)
        container = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[extension_field, target_field, delete_button],
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                    error_text,
                ],
                spacing=4,
            ),
            padding=8,
            border_radius=6,
        )
        row = _RuleRow(
            container=container,
            extension_field=extension_field,
            target_field=target_field,
            error_text=error_text,
        )
        delete_button.on_click = lambda e: self._handle_delete_row(row)
        return row

    def _handle_add_rule(self, e: ft.ControlEvent) -> None:
        new_row = self._build_row("", "")
        self._rows.insert(0, new_row)
        self._rows_column.controls.insert(0, new_row.container)
        self._rows_column.update()
        self._validate()

    def _handle_sort_by_target_folder(self, e: ft.ControlEvent) -> None:
        self._rows.sort(key=lambda row: (row.target_field.value or "").lower())
        self._rows_column.controls = [row.container for row in self._rows]
        self._rows_column.update()

    def _handle_delete_row(self, row: _RuleRow) -> None:
        self._rows.remove(row)
        self._rows_column.controls.remove(row.container)
        self._rows_column.update()
        self._validate()

    def _handle_field_change(self, e: ft.ControlEvent) -> None:
        self._validate()

    def _validate(self) -> None:
        rows_valid = self._validate_rows()
        fallback_valid = self._validate_fallback_field()
        subdirectory_valid = self._validate_subdirectory_field()

        self._on_validity_changed(rows_valid and fallback_valid and subdirectory_valid)

    def _validate_rows(self) -> bool:
        extension_to_rows: dict[str, list[_RuleRow]] = {}
        messages_by_row: dict[int, list[str]] = {
            id(row): self._required_field_messages(row, extension_to_rows) for row in self._rows
        }

        for rows_with_extension in extension_to_rows.values():
            if len(rows_with_extension) > 1:
                for row in rows_with_extension:
                    messages_by_row[id(row)].append("Duplicate extension.")

        for row in self._rows:
            self._apply_row_feedback(row, messages_by_row[id(row)])

        return not any(messages_by_row.values())

    def _required_field_messages(
        self, row: _RuleRow, extension_to_rows: dict[str, list[_RuleRow]]
    ) -> list[str]:
        normalized_extension = (row.extension_field.value or "").strip().lower().lstrip(".")
        target_value = (row.target_field.value or "").strip()

        messages = []
        if not normalized_extension:
            messages.append("Extension is required.")
        if not target_value:
            messages.append("Target folder is required.")
        if normalized_extension:
            extension_to_rows.setdefault(normalized_extension, []).append(row)

        return messages

    def _apply_row_feedback(self, row: _RuleRow, messages: list[str]) -> None:
        is_invalid = bool(messages)
        row.container.bgcolor = ft.Colors.with_opacity(0.15, ft.Colors.RED) if is_invalid else None
        row.error_text.value = " ".join(messages)
        row.error_text.visible = is_invalid
        row.container.update()
        row.error_text.update()

    def _validate_fallback_field(self) -> bool:
        is_valid = bool((self._fallback_field.value or "").strip())
        self._fallback_error.value = "" if is_valid else "Required."
        self._fallback_error.visible = not is_valid
        self._fallback_error.update()
        return is_valid

    def _validate_subdirectory_field(self) -> bool:
        # A subdirectory folder matching a rule's target folder is allowed —
        # both the swept subdirectories and that rule's files simply land in
        # the same folder.
        is_valid = bool((self._subdirectory_field.value or "").strip())
        self._subdirectory_error.value = "" if is_valid else "Required."
        self._subdirectory_error.visible = not is_valid
        self._subdirectory_error.update()
        return is_valid
