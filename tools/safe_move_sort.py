"""Move-only sorter for recovered files. Never deletes files or folders."""

from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path

PHOTO_EXTS = {
    ".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".gif", ".bmp",
    ".tif", ".tiff", ".raw", ".cr2", ".nef", ".arw", ".dng",
}
VIDEO_EXTS = {
    ".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".3gp", ".m4v",
    ".mts", ".m2ts", ".mpg", ".mpeg", ".webm",
}


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in PHOTO_EXTS:
        return "photos"
    if ext in VIDEO_EXTS:
        return "videos"
    return "other"


def unique_dest(dest: Path) -> Path:
    """Avoid overwriting existing files by appending _1, _2, etc."""
    if not dest.exists():
        return dest
    stem, suffix = dest.stem, dest.suffix
    i = 1
    while True:
        candidate = dest.with_name(f"{stem}_{i}{suffix}")
        if not candidate.exists():
            return candidate
        i += 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Move-only sorter (never deletes anything).")
    parser.add_argument("source", type=Path, help="Source folder containing recovered files.")
    parser.add_argument("dest", type=Path, help="Destination root folder on target drive (never E:).")
    parser.add_argument("--apply", action="store_true", help="Actually move files (default is dry-run).")
    args = parser.parse_args()

    src_root = args.source.resolve()
    dst_root = args.dest.resolve()

    if str(dst_root).upper().startswith("E:"):
        raise SystemExit("Blocked: destination must NEVER be E:.")
    if not src_root.is_dir():
        raise SystemExit(f"Source folder not found: {src_root}")

    planned = 0
    for item in src_root.rglob("*"):
        if not item.is_file():
            continue
        if dst_root in item.resolve().parents:
            continue

        cat = category_for(item)
        mtime = datetime.fromtimestamp(item.stat().st_mtime)
        target_dir = dst_root / cat / f"{mtime:%Y-%m}"
        target_path = unique_dest(target_dir / item.name)
        planned += 1

        if args.apply:
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(item), str(target_path))
        elif planned <= 20:
            print(f"[DRY-RUN] {item} -> {target_path}")

    mode = "Moved" if args.apply else "Planned (dry-run)"
    print(f"{mode}: {planned:,} files. Empty folders were left untouched (delete manually if desired).")


if __name__ == "__main__":
    main()
