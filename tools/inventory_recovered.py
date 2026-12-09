"""Strictly read-only inventory of a recovered folder (counts, sizes, zero-byte check, extensions)."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path

PHOTO_EXTS = {
    ".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".gif", ".bmp",
    ".tif", ".tiff", ".raw", ".cr2", ".nef", ".arw", ".dng",
}
VIDEO_EXTS = {
    ".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".3gp", ".m4v",
    ".mts", ".m2ts", ".mpg", ".mpeg", ".webm",
}


def classify(ext: str) -> str:
    ext = ext.lower()
    if ext in PHOTO_EXTS:
        return "photos"
    if ext in VIDEO_EXTS:
        return "videos"
    return "other"


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only inventory of recovered files.")
    parser.add_argument("target", type=Path, help="Folder path to inspect (read-only).")
    args = parser.parse_args()

    root = args.target
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Folder not found: {root}")

    cat_counts: Counter[str] = Counter()
    cat_bytes: defaultdict[str, int] = defaultdict(int)
    ext_counts: Counter[str] = Counter()
    zero_byte = 0
    errors = 0

    for item in root.rglob("*"):
        try:
            if not item.is_file():
                continue
            size = item.stat().st_size
            ext = item.suffix.lower() or "<no_ext>"
            cat = classify(ext)
            cat_counts[cat] += 1
            cat_bytes[cat] += size
            ext_counts[ext] += 1
            if size == 0:
                zero_byte += 1
        except OSError:
            errors += 1

    total_files = sum(cat_counts.values())
    total_gb = sum(cat_bytes.values()) / (1024 ** 3)
    print(f"Target: {root}")
    print(f"Total files: {total_files:,} ({total_gb:.2f} GB) | Zero-byte: {zero_byte:,} | Read errors: {errors:,}")
    for cat in ("photos", "videos", "other"):
        gb = cat_bytes[cat] / (1024 ** 3)
        print(f"  {cat:<7}: {cat_counts[cat]:>8,} files  ({gb:.2f} GB)")

    print("Top extensions:")
    for ext, count in ext_counts.most_common(15):
        print(f"  {ext:<10} {count:>8,}")


if __name__ == "__main__":
    main()
