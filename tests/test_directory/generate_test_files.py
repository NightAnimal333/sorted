#!/usr/bin/env python3
"""Creates empty files with random extensions for manually testing Sorted.

Run with no arguments to populate this same directory:
    python generate_test_files.py
"""

import argparse
import random
from pathlib import Path

KNOWN_EXTENSIONS = [
    "ppt", "pptx", "pdf", "png", "jpg", "jpeg", "bmp", "doc", "docx", "odt",
    "txt", "xls", "xlsx", "mp3", "wav", "flac", "avi", "wmv", "mp4", "exe",
    "apk", "msi", "deb", "rar", "7z", "zip", "tar", "iso", "mdf", "torrent",
]
UNKNOWN_EXTENSIONS = ["xyz", "foo", "bak", "dat", "tmp", "log", "cfg"]
ALL_EXTENSIONS = KNOWN_EXTENSIONS + UNKNOWN_EXTENSIONS


def generate(target_dir: Path, file_count: int, subdirectory_count: int) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)

    for index in range(file_count):
        extension = random.choice(ALL_EXTENSIONS)
        (target_dir / f"test_file_{index:03d}.{extension}").touch()

    for index in range(subdirectory_count):
        (target_dir / f"test_folder_{index}").mkdir(exist_ok=True)

    print(
        f"Created {file_count} files ({len(KNOWN_EXTENSIONS)} known + "
        f"{len(UNKNOWN_EXTENSIONS)} unknown extensions) and "
        f"{subdirectory_count} subdirectories in {target_dir}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dir", type=Path, default=Path(__file__).parent,
        help="Directory to populate (default: this script's own directory)",
    )
    parser.add_argument("--files", type=int, default=40, help="Number of files to create")
    parser.add_argument(
        "--subdirs", type=int, default=3,
        help="Number of empty subdirectories to create (for testing the subdirectory sweep)",
    )
    args = parser.parse_args()
    generate(args.dir, args.files, args.subdirs)
