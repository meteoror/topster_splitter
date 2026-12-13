from PIL import Image
from pathlib import Path
import shutil

SOURCE = "topster.png"
OUTPUT = Path("stickers_quadrants")

SIZE = 2500
GRID = 10
CELL = SIZE // GRID

GAP = 15
STICKER = CELL - GAP

# Remove previous output
if OUTPUT.exists():
    shutil.rmtree(OUTPUT)

OUTPUT.mkdir()

image = Image.open(SOURCE).convert("RGB")

if image.size != (SIZE, SIZE):
    raise ValueError(f"Expected 2500x2500, got {image.size}")

# Four quadrants: top-left, top-right, bottom-left, bottom-right
quadrants = [
    ("top_left", 0, 0),
    ("top_right", 5, 0),
    ("bottom_left", 0, 5),
    ("bottom_right", 5, 5),
]

for name, start_col, start_row in quadrants:

    folder = OUTPUT / name
    individual = folder / "individual"
    individual.mkdir(parents=True)

    sheet = Image.new("RGB", (1250, 1250), "white")
    cutlines = []

    for row in range(5):
        for col in range(5):

            index = row * 5 + col + 1

            # Original image coordinates
            left = (start_col + col) * CELL
            top = (start_row + row) * CELL

            sticker = image.crop((
                left, top,
                left + CELL, top + CELL
            ))

            sticker.save(
                individual / f"sticker_{index:02}.png"
            )

            sticker = sticker.resize(
                (STICKER, STICKER),
                Image.Resampling.LANCZOS
            )

            # Coordinates within the new sheet
            x = col * CELL + GAP // 2
            y = row * CELL + GAP // 2

            sheet.paste(sticker, (x, y))

            cutlines.append(
                (x, y, x + STICKER, y + STICKER)
            )

    # Save design
    sheet.save(folder / "design.png", dpi=(250, 250))

    # Generate cutline SVG
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg"',
        ' width="5in" height="5in"',
        ' viewBox="0 0 1250 1250">'
    ]

    for x1, y1, x2, y2 in cutlines:
        svg.append(
            f'<rect x="{x1}" y="{y1}" '
            f'width="{x2-x1}" height="{y2-y1}" '
            f'fill="none" stroke="#ff00ff" stroke-width="2"/>'
        )

    svg.append("</svg>")

    (folder / "cutlines.svg").write_text(
        "\n".join(svg)
    )

    print(f"Generated: {name}")

print("\nAll four sticker sheets generated!")
