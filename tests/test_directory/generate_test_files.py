#!/usr/bin/env python3
"""Creates empty files with random extensions for manually testing Sorted.

Run with no arguments to populate this same directory:
    python generate_test_files.py
"""

import argparse
import os
import random
from pathlib import Path

KNOWN_EXTENSIONS = [
    "ppt", "pptx", "pdf", "png", "jpg", "jpeg", "bmp", "doc", "docx", "odt",
    "txt", "xls", "xlsx", "mp3", "wav", "flac", "avi", "wmv", "mp4", "exe",
    "apk", "msi", "deb", "rar", "7z", "zip", "tar", "iso", "mdf", "torrent",
]
UNKNOWN_EXTENSIONS = ["xyz", "foo", "bak", "dat", "tmp", "log", "cfg"]
ALL_EXTENSIONS = KNOWN_EXTENSIONS + UNKNOWN_EXTENSIONS


def generate(target_dir: Path, file_count: int, subdirectory_count: int, size_kb: int) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)

    for index in range(file_count):
        extension = random.choice(ALL_EXTENSIONS)
        file_path = target_dir / f"test_file_{index:03d}.{extension}"
        if size_kb > 0:
            file_path.write_bytes(os.urandom(size_kb * 1024))
        else:
            file_path.touch()

    for index in range(subdirectory_count):
        (target_dir / f"test_folder_{index}").mkdir(exist_ok=True)

    size_note = f", {size_kb} KB each (~{file_count * size_kb / 1024:.1f} MB total)" if size_kb > 0 else ""
    print(
        f"Created {file_count} files ({len(KNOWN_EXTENSIONS)} known + "
        f"{len(UNKNOWN_EXTENSIONS)} unknown extensions){size_note} and "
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
    parser.add_argument(
        "--size-kb", type=int, default=0,
        help="KB of random data to write to each file (default: 0, i.e. empty/touch). "
        "Use e.g. 100 to stress-test with realistic file sizes, e.g. --files 400 --size-kb 100.",
    )
    args = parser.parse_args()
    generate(args.dir, args.files, args.subdirs, args.size_kb)
