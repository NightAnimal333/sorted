from __future__ import annotations

import flet as ft

from sorted import constants
from sorted.config.profiles import ProfileHistory
from sorted.config.repository import ConfigRepository
from sorted.core.undo import UndoManager
from sorted.ui.app import SortedApp


def main(page: ft.Page) -> None:
    page.title = constants.APP_NAME
    SortedApp(
        page,
        repository=ConfigRepository(),
        profile_history=ProfileHistory(),
        undo_manager=UndoManager(),
    )


if __name__ == "__main__":
    ft.run(main, name=constants.APP_NAME)
