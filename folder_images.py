"""Create a square sticker board from a folder of image files."""

import argparse
import math
import random
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps


REFERENCE_SIZE = 2500
REFERENCE_GRID = 10
CELL = REFERENCE_SIZE // REFERENCE_GRID
GAP = 15
STICKER = CELL - GAP
OUTPUT_NAME = "stickers_custom"
SUPPORTED_EXTENSIONS = {
    ".bmp",
    ".gif",
    ".jpeg",
    ".jpg",
    ".png",
    ".tif",
    ".tiff",
    ".webp",
}


def _read_square(path: Path) -> Image.Image:
    """Orient an image, crop its center to a square, and fit it to one grid cell."""
    with Image.open(path) as source:
        source.load()
        image = ImageOps.exif_transpose(source).convert("RGBA")

    width, height = image.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    image = image.crop((left, top, left + side, top + side))

    background = Image.new("RGBA", image.size, "white")
    image = Image.alpha_composite(background, image).convert("RGB")
    return image.resize((CELL, CELL), Image.Resampling.LANCZOS)


def _write_cutlines(
    path: Path, rectangles: list[tuple[int, int, int, int]], size: int
) -> None:
    sheet_inches = size / 250
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg"',
        f' width="{sheet_inches:g}in" height="{sheet_inches:g}in"',
        f' viewBox="0 0 {size} {size}">',
    ]
    for x1, y1, x2, y2 in rectangles:
        svg.append(
            f'<rect x="{x1}" y="{y1}" '
            f'width="{x2 - x1}" height="{y2 - y1}" '
            'fill="none" stroke="#ff00ff" stroke-width="2"/>'
        )
    svg.append("</svg>")
    path.write_text("\n".join(svg), encoding="utf-8")


def process_folder(
    source: Path,
    output: Path,
    randomize: bool = False,
    moodboard_only: bool = False,
) -> tuple[int, list[str]]:
    """Build a square sticker sheet sized to fit images directly in source."""
    if not source.is_dir():
        raise NotADirectoryError(f"Image folder does not exist: {source}")

    paths = sorted(
        (
            path
            for path in source.iterdir()
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )
    if randomize:
        random.shuffle(paths)
    if not paths:
        raise ValueError(f"No supported images found in: {source}")

    images: list[Image.Image] = []
    skipped: list[str] = []
    for path in paths:
        try:
            images.append(_read_square(path))
        except (OSError, ValueError, Image.DecompressionBombError):
            skipped.append(path.name)

    if not images:
        details = f" Unreadable files: {', '.join(skipped)}." if skipped else ""
        raise ValueError(f"No readable supported images found in: {source}.{details}")
    grid = math.isqrt(len(images) - 1) + 1
    sheet_size = grid * CELL
    individual = output / "individual"
    output.mkdir(parents=True, exist_ok=True)

    if individual.is_dir():
        for existing in individual.glob("sticker_*.png"):
            if re.fullmatch(r"sticker_\d{3,}\.png", existing.name):
                existing.unlink()
        if moodboard_only and not any(individual.iterdir()):
            individual.rmdir()
    if moodboard_only:
        cutlines_path = output / "cutlines.svg"
        if cutlines_path.exists():
            cutlines_path.unlink()
    else:
        individual.mkdir(parents=True, exist_ok=True)

    sheet = Image.new("RGB", (sheet_size, sheet_size), "white")
    cutlines = []

    for index, square in enumerate(images, start=1):
        if not moodboard_only:
            square.save(individual / f"sticker_{index:03}.png")
        sticker = square.resize((STICKER, STICKER), Image.Resampling.LANCZOS)

        row, col = divmod(index - 1, grid)
        x = col * CELL + GAP // 2
        y = row * CELL + GAP // 2
        sheet.paste(sticker, (x, y))
        cutlines.append((x, y, x + STICKER, y + STICKER))

    sheet.save(output / "design.png", dpi=(250, 250))
    if not moodboard_only:
        _write_cutlines(output / "cutlines.svg", cutlines, sheet_size)
    return len(images), skipped


def _choose_folder() -> Path | None:
    try:
        from tkinter import TclError, Tk, filedialog
    except ImportError as error:
        raise RuntimeError(f"Folder picker is unavailable: {error}") from error

    try:
        root = Tk()
        root.withdraw()
        try:
            selected = filedialog.askdirectory(title="Choose a folder of images")
        finally:
            root.destroy()
    except TclError as error:
        raise RuntimeError(f"Could not open the folder picker: {error}") from error
    return Path(selected) if selected else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Crop images from a folder into an automatically sized square layout."
    )
    parser.add_argument(
        "folder",
        nargs="?",
        help="folder containing images (opens a folder picker if omitted)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help=f"output folder (default: <image folder>\\{OUTPUT_NAME})",
    )
    parser.add_argument(
        "--randomize",
        action="store_true",
        help="shuffle the image order before placing images on the sheet",
    )
    parser.add_argument(
        "--moodboard_only",
        action="store_true",
        help="only generate design.png; remove individual stickers and cutlines",
    )
    args = parser.parse_args(argv)

    try:
        source = Path(args.folder) if args.folder else _choose_folder()
        if source is None:
            print("No folder selected.")
            return 0
        output = args.output or source / OUTPUT_NAME
        count, skipped = process_folder(
            source,
            output,
            randomize=args.randomize,
            moodboard_only=args.moodboard_only,
        )
    except (FileNotFoundError, NotADirectoryError, RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    grid = math.isqrt(count - 1) + 1
    print(f"Created a {grid}x{grid} sheet with {count} image(s) in: {output}")
    if skipped:
        print(f"Skipped unreadable image(s): {', '.join(skipped)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
