# Sorted

Sorted is an interactive, cross-platform (Windows + Linux) desktop app that organizes a messy folder by moving files into subfolders based on their extension - for example, `.pdf` files go into `pdfs/`, `.jpg` files go into `images/`, and so on.

It began as [`cleaner.ps1`](cleaner.ps1), a small PowerShell script that hardcoded a fixed set of `mkdir`/`mv` commands for one folder. `sorted/` is its full reimplementation as a proper desktop app: instead of editing a script to change the rules, you edit them through a UI, save/load them as named "profiles," and can point the app at any directory instead of just the one it happens to sit in.

<img width="3175" height="1787" alt="image" src="https://github.com/user-attachments/assets/f8e490e8-3e5a-48c7-b937-48f69b39692a" />

## What it does and how it works

1. **Pick a directory.** Use the native folder picker to choose which directory to organize.
2. **Review/edit the sorting rules.** A rules table maps file extensions to target folder names (e.g. `pdf → pdfs`). You can add, edit, delete, or re-sort rules, plus set a fallback folder (for extensions with no rule) and a subdirectory folder (see below). A toggle next to the Subdirectory Folder field switches the same panel over to the **exclude rules** view (see below).
3. **Run.** Click **Run**, confirm in the dialog that appears, and the app moves every file in the chosen directory into its mapped subfolder, creating subfolders as needed. A summary dialog reports how many files moved successfully, how many failed, and how many were excluded (and why).
4. **Undo.** The most recent run can be reversed with **Undo Last Run**, which moves everything back to where it came from. If a destination file was recreated in the meantime, that item is reported as unable to restore rather than silently overwritten.
5. **View the log.** **View Last Run log** shows exactly what happened (or didn't) on the last run or undo.
6. **Save/load profiles.** Rule sets are saved as JSON "profiles." A dropdown lists recently used profiles plus a "Browse…" option; **Save**/**Save As…** write the current rules to disk. On first launch, with no profile yet used, the app writes out its built-in defaults as a starting profile and reuses it on every subsequent launch unless you switch profiles.

Some behavior worth mentioning:
- Sorting only looks at the **top level** of the chosen directory - it does not recurse into subfolders.
- A folder that is itself one of the rule targets, the fallback folder, or the subdirectory folder is never treated as something to sort - the app skips its own managed output folders silently (they never appear in the summary).
- If a move would overwrite an existing file, that file is skipped and reported as a conflict rather than being overwritten.
- Excluded entries (see **Exclude rules** below) are different from managed-folder skips: they're left alone too, but each one is explicitly listed in the run summary so it's clear the app saw it and chose not to touch it.

## Sorting rules

Each rule is an `extension → target folder` mapping (e.g. `png → images`). When you run a sort:

- **Files** are moved based on their extension: the app looks up the file's extension (case-insensitive, dot stripped) in the rule list and moves it into the matching target folder, creating that folder if it doesn't exist yet.
- **Extensions with no matching rule** go into the **fallback folder** (default: `other`).
- **Subdirectories** at the top level are left alone by default. If you check **"Sort subdirectories"** before running, top-level folders (other than the app's own managed folders) are swept into a single **subdirectory folder**.
- **Rules are validated before you can run a sort**: every row needs both an extension and a target folder, and no extension may be mapped twice - invalid rows are highlighted in red with an inline error, and **Run** stays disabled until they're fixed.
- It's fine for the subdirectory folder to match one of the rules' target folders - both swept subdirectories and that rule's files simply land in the same place.

The built-in default rule set is:

| Extensions | Target folder |
|---|---|
| `ppt`, `pptx` | `presentations` |
| `pdf` | `pdfs` |
| `png`, `jpg`, `jpeg`, `bmp` | `images` |
| `doc`, `docx`, `odt`, `txt` | `text` |
| `xls`, `xlsx` | `spreadsheets` |
| `mp3`, `wav`, `flac` | `sounds` |
| `avi`, `wmv`, `mp4` | `videos` |
| `exe`, `apk`, `msi`, `deb` | `setups` |
| `rar`, `7z`, `zip`, `tar` | `archives` |
| `iso`, `mdf` | `disk_images` |
| `torrent` | `torrents` |
| *(anything else)* | `other` (fallback) |

All of this is editable at runtime through the rules editor - the table above is just the starting point, not a fixed policy.

## Exclude rules

Exclude rules let you say "leave this alone" - for a specific extension, an exact filename, or a top-level directory name - so a sort never touches it, no matter what the rules table would otherwise do with it.

- **Toggle between views.** The rules editor panel shows either the rules table or the exclude rules table at a time - never both at once. A button next to the Subdirectory Folder field switches between "Show Exclude Rules" and "Show Rules"; the Add button and its behavior follow whichever view is active, and **Sort by Target Folder** only appears in the rules view (it doesn't apply to excludes).
- **Each exclude rule has a type and a value**: **Extension**, **Filename**, or **Directory**, picked explicitly from a dropdown per row - there's no guessing whether a plain value like `conf` means an extension or a filename.
  - **Extension** and **Filename** rules only ever match files; **Directory** rules only ever match top-level folders.
  - **Filename** and **Directory** matches are exact (case-insensitive); **Extension** matches are compared the same way rule extensions are (case-insensitive, leading dot ignored).
- **Checked before anything else.** For every top-level entry, Sorted checks the exclude rules first - a match skips the entry entirely (no move, no sweep into the subdirectory folder) before the normal extension-based or subdirectory-sweep logic ever runs.
- **Validated the same way rules are.** An extension can't be both included by a rule and excluded by an extension-type exclude rule - both the rule row and the exclude row turn red with an error, and **Run** stays disabled until it's resolved. Two identical exclude rules (same type and value) are likewise flagged as duplicates.
- Exclude rules are saved and loaded as part of a profile, same as the rules table.

## Where profiles are stored

Saved profiles themselves (the JSON rule files) live wherever *you* choose via **Save**/**Save As…** - there's no fixed location for them.

The app also keeps two small files of its own in an OS-specific, per-app config directory resolved by [`platformdirs`](https://pypi.org/project/platformdirs/):

- `recent_profiles.json` - the list of paths behind the profile dropdown.
- `default_profile.json` - the built-in default rules, written out the first time the app launches with no profile history yet, and reused on every subsequent launch until you switch profiles.

That directory is:

- **Windows:** `%LOCALAPPDATA%\Sorted\Sorted\` - e.g. `C:\Users\<you>\AppData\Local\Sorted\Sorted\`. It's nested twice (`Sorted\Sorted`) because `platformdirs` uses the app name as the app-author too when none is given, and it's under `Local`, not `Roaming`, app data.
- **Linux:** `~/.config/Sorted/` (or `$XDG_CONFIG_HOME/Sorted/` if that variable is set).

If a profile listed in `recent_profiles.json` is deleted from disk, the app detects that on startup, shows a "Profiles not found" dialog listing the missing paths, and removes them from the recents list.

## Tech stack

| Concern | Choice | Why |
|---|---|---|
| UI framework | [Flet](https://flet.dev) | Pure Python, Material-style widgets, built-in native file/directory picker, packages to a standalone binary via `flet build` for both Windows and Linux. |
| Config path resolution | [`platformdirs`](https://pypi.org/project/platformdirs/) | Resolves the OS-appropriate per-app config directory (see [Where profiles are stored](#where-profiles-are-stored)) for the *recent-profiles index* and default profile - the profiles themselves are saved wherever the user chooses. |
| File moves | `shutil.move` + `pathlib.Path` | `shutil.move` (rather than `os.rename`) works across filesystems/drives, which matters on Windows. |
| Packaging | `flet build windows` / `flet build linux` | Produces a standalone binary per OS (built separately on each target OS). |
| Testing | `pytest` | The core logic (`config/`, `core/`) has no Flet imports, so it's fully unit-testable without a UI harness. |
| Dependency/env management | [`uv`](https://docs.astral.sh/uv/) | `pyproject.toml` + `uv.lock`-managed virtual environment. |

### Project layout

```
sorted/
├── pyproject.toml
├── src/
│   ├── main.py                    # flet build's required top-level entry shim
│   └── sorted/
│       ├── __main__.py            # wires everything together, launches the app
│       ├── constants.py           # app name, default folder names, default rules
│       ├── config/
│       │   ├── models.py          # SortingRule, ExcludeRule, SortingConfig
│       │   ├── repository.py      # ConfigRepository - load/save a config as JSON
│       │   └── profiles.py        # ProfileHistory - tracks recently used profile paths
│       ├── core/
│       │   ├── models.py          # MoveOperation, ExcludedEntry
│       │   ├── sorter.py          # FileSorter - the actual sorting logic
│       │   └── undo.py            # UndoManager - reverses the last run
│       └── ui/                    # Flet UI panels (app shell, profile bar, directory
│                                   # picker, run panel, rules editor, log panel, dialogs)
└── tests/                         # pytest suite covering config/ and core/
```

## Running it

From the `sorted/` directory (with [`uv`](https://docs.astral.sh/uv/) installed):

```
uv sync
uv run python -m sorted
```

Run the test suite with:

```
uv run pytest
```

## Building it

This is optional - `uv run python -m sorted` is all you need day-to-day. This
section is for producing a standalone, distributable executable via
`flet build`, which actually generates a real Flutter project and compiles it
natively, so it needs more than just Python installed.

### Prerequisites (one-time, per machine)

**Windows:**
- **Visual Studio Build Tools 2022** with the "Desktop development with C++"
  workload (the MSVC compiler Flutter's Windows target needs). Either use the
  [Visual Studio Installer](https://visualstudio.microsoft.com/downloads/) and
  tick that workload, or install headlessly:
  ```
  winget install --id Microsoft.VisualStudio.2022.BuildTools --silent --override "--wait --quiet --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
  ```
- **Windows Developer Mode** enabled: Settings → Privacy & Security → For
  Developers → Developer Mode. Flutter needs this for symlink support when
  bundling plugins - the build fails with an explicit message telling you to
  turn it on if it's missing.
- You do **not** need to install the Flutter SDK yourself - `flet build`
  downloads and manages its own pinned copy the first time you run it
  (prompts for confirmation; pass `--yes` to skip the prompt).

**Linux:**
- `clang`, `cmake`, `ninja-build`, and GTK development libraries
  (`libgtk-3-dev`) - Flutter's Linux desktop target needs these to compile.
- Same as Windows: `flet build` manages its own Flutter SDK copy, no manual
  install needed.

Linux builds must happen on an actual Linux machine - Flutter desktop builds
are host-platform-specific and can't be cross-compiled from Windows.

### Build

From the `sorted/` directory:

```
uv run flet build windows   # on Windows
uv run flet build linux     # on Linux
```

`flet build` prints the exact output location when it finishes (under
`build/`).

Known gotchas on Windows:

- If the build fails with a `UnicodeEncodeError` mentioning `charmap`/`●`,
  that's the CLI's fancy progress display hitting a console encoding
  limitation, not a real build failure - rerun with `--no-rich-output` (or set
  `$env:PYTHONUTF8="1"` first).
- If it fails with `file INSTALL cannot find "C:/WINDOWS/System32/vcruntime140_1.dll"`,
  that's [a known upstream bug](https://github.com/flet-dev/flet/issues/6436):
  the 32-bit CMake bundled inside VS Build Tools gets WOW64-redirected to
  `SysWOW64` instead of the real (64-bit) `System32`, where that file doesn't
  exist for 32-bit processes. Fixed in `serious_python` 4.3.0
  ([flet-dev/serious-python#227](https://github.com/flet-dev/serious-python/pull/227)) -
  make sure `flet`/`flet-desktop`/`flet-cli` are on a version that pulls that
  in (`0.86.0.dev2` or later at time of writing; check for a stable `0.86.x`+
  release by then). `--clear-cache` alone does **not** fix this - it's not a
  stale-cache issue.
