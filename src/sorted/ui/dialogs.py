from __future__ import annotations

from pathlib import Path

import flet as ft

from sorted.core.models import ExcludedEntry, MoveOperation


def show_run_summary_dialog(page: ft.Page, operations: list[MoveOperation | ExcludedEntry]) -> None:
    moves = [op for op in operations if isinstance(op, MoveOperation)]
    excluded = [op for op in operations if isinstance(op, ExcludedEntry)]
    succeeded = [op for op in moves if op.success]
    failed = [op for op in moves if not op.success]

    content_controls: list[ft.Control] = [
        ft.Text(
            value=f"{len(succeeded)} moved successfully, {len(failed)} failed, "
            f"{len(excluded)} excluded."
        )
    ]
    if failed:
        content_controls.append(ft.Divider())
        content_controls.extend(
            ft.Text(value=f"• {op.source.name}: {op.error}", size=12) for op in failed
        )
    if excluded:
        content_controls.append(ft.Divider())
        content_controls.extend(
            ft.Text(
                value=f"• {entry.path.name}: excluded ({entry.rule.kind} rule "
                f"'{entry.rule.value}')",
                size=12,
            )
            for entry in excluded
        )

    dialog = ft.AlertDialog(
        title=ft.Text(value="Sort Complete"),
        content=ft.Column(controls=content_controls, tight=True, scroll=ft.ScrollMode.AUTO),
        actions=[ft.TextButton(content="OK", on_click=lambda e: page.pop_dialog())],
    )
    page.show_dialog(dialog)


def show_conflict_dialog(page: ft.Page, conflicts: list[MoveOperation]) -> None:
    content_controls = [
        ft.Text(value=f"• {op.destination.name}: {op.error}", size=12) for op in conflicts
    ]
    dialog = ft.AlertDialog(
        title=ft.Text(value="Some items couldn't be restored"),
        content=ft.Column(controls=content_controls, tight=True, scroll=ft.ScrollMode.AUTO),
        actions=[ft.TextButton(content="OK", on_click=lambda e: page.pop_dialog())],
    )
    page.show_dialog(dialog)


def show_log_dialog(page: ft.Page, operations: list[MoveOperation | ExcludedEntry]) -> None:
    content: ft.Control
    if not operations:
        content = ft.Text(value="No operations recorded yet.")
    else:
        content = ft.Column(
            controls=[_build_log_entry(op) for op in operations],
            tight=True,
            scroll=ft.ScrollMode.AUTO,
        )

    dialog = ft.AlertDialog(
        title=ft.Text(value="Last Run Log"),
        content=content,
        actions=[ft.TextButton(content="Close", on_click=lambda e: page.pop_dialog())],
    )
    page.show_dialog(dialog)


def _build_log_entry(operation: MoveOperation | ExcludedEntry) -> ft.Control:
    if isinstance(operation, ExcludedEntry):
        text = f"{operation.path.name}: excluded ({operation.rule.kind} rule '{operation.rule.value}')"
        icon = ft.Icon(icon=ft.Icons.BLOCK, color=ft.Colors.GREY)
    elif operation.success:
        text = f"{operation.source.name} → {operation.destination.parent.name}/"
        icon = ft.Icon(icon=ft.Icons.CHECK_CIRCLE_OUTLINE, color=ft.Colors.GREEN)
    else:
        text = f"{operation.source.name}: {operation.error}"
        icon = ft.Icon(icon=ft.Icons.ERROR_OUTLINE, color=ft.Colors.RED)
    return ft.Row(controls=[icon, ft.Text(value=text, expand=True)], spacing=8)


def show_profile_saved_dialog(page: ft.Page, file_name: str) -> None:
    dialog = ft.AlertDialog(
        title=ft.Text(value="Profile Saved"),
        content=ft.Text(value=f"Profile saved successfully as {file_name}"),
        actions=[ft.TextButton(content="OK", on_click=lambda e: page.pop_dialog())],
    )
    page.show_dialog(dialog)


def show_missing_profiles_dialog(page: ft.Page, missing_paths: list[Path]) -> None:
    dialog = ft.AlertDialog(
        title=ft.Text(value="Profiles not found"),
        content=ft.Column(
            controls=[ft.Text(value=f"• {p}", size=12) for p in missing_paths],
            tight=True,
            scroll=ft.ScrollMode.AUTO,
        ),
        actions=[ft.TextButton(content="OK", on_click=lambda e: page.pop_dialog())],
    )
    page.show_dialog(dialog)


def show_run_confirmation_dialog(page: ft.Page, directory: Path, on_confirm) -> None:
    async def handle_confirm(e: ft.ControlEvent) -> None:
        page.pop_dialog()
        await on_confirm()

    dialog = ft.AlertDialog(
        title=ft.Text(value="Run Sort?"),
        content=ft.Text(value=f'This will sort files in "{directory}". Continue?'),
        actions=[
            ft.TextButton(content="Cancel", on_click=lambda e: page.pop_dialog()),
            ft.Button(content="Run", on_click=handle_confirm),
        ],
    )
    page.show_dialog(dialog)
