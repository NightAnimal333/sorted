"""Flat entry point required by `flet build`'s packaging convention.

`flet build` looks for a top-level `main.py` inside the app path (here,
`src/`) and doesn't support a package-style `__main__.py`. This shim just
delegates to the real application code in the `sorted` package, so the
package layout doesn't need to be flattened for packaging.
"""

import flet as ft

from sorted import constants
from sorted.__main__ import main

ft.run(main, name=constants.APP_NAME)
